from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import Member, XPTransaction, Message
from commands.router import route_command
from utils.helpers import send_whatsapp_message

router = APIRouter()

XP_RULES = {
    "textMessage": 1,
    "stickerMessage": 1,
    "audioMessage": 3,
    "imageMessage": 2,
    "videoMessage": 2,
    "documentMessage": 2,
    "quotedMessage": 1,
}


def award_xp(db, member: Member, message_type: str) -> int:
    amount = XP_RULES.get(message_type, 0)
    if amount == 0:
        return 0

    member.xp += amount
    db.add(XPTransaction(member_id=member.id, amount=amount, reason="message"))
    db.commit()
    db.refresh(member)
    return amount


def deduct_xp_for_deletion(db, whatsapp_message_id: str):
    original = db.query(Message).filter(
        Message.whatsapp_message_id == whatsapp_message_id
    ).first()

    if not original or original.xp_earned == 0:
        return

    member = db.query(Member).filter(Member.id == original.member_id).first()
    if not member:
        return

    member.xp = max(0, member.xp - original.xp_earned)
    db.add(XPTransaction(
        member_id=member.id,
        amount=-original.xp_earned,
        reason="spam_penalty"
    ))
    original.xp_earned = 0
    db.commit()

    print(f"XP CLAWED BACK: -{original.xp_earned} from {member.name} | new total: {member.xp}")


@router.post("/webhook")
async def receive_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.json()

    webhook_type = body.get("typeWebhook")
    if webhook_type != "incomingMessageReceived":
        return {"status": "ignored"}

    whatsapp_message_id = body.get("idMessage")

    # Idempotency check: has this exact message already been processed?
    existing = db.query(Message).filter(
        Message.whatsapp_message_id == whatsapp_message_id
    ).first()
    if existing:
        return {"status": "duplicate, ignored"}

    sender_data = body.get("senderData", {})
    message_data = body.get("messageData", {})

    whatsapp_id = sender_data.get("sender")
    group_id = sender_data.get("chatId")
    sender_name = sender_data.get("senderName")
    message_type = message_data.get("typeMessage")

    if message_type == "deletedMessage":
        deleted_data = message_data.get("deletedMessageData", {})
        stanza_id = deleted_data.get("stanzaId")
        if stanza_id:
            deduct_xp_for_deletion(db, stanza_id)
        return {"status": "deletion processed"}

    text_message_data = message_data.get("textMessageData", {})
    text = text_message_data.get("textMessage", "")

    member = db.query(Member).filter(Member.whatsapp_id == whatsapp_id).first()

    if not member:
        member = Member(whatsapp_id=whatsapp_id, group_id=group_id, name=sender_name)
        db.add(member)
        db.commit()
        db.refresh(member)
        print(f"NEW MEMBER REGISTERED: {member.name} (id={member.id})")

    effective_type = message_type
    reply = route_command(text, member, db)
    if reply is not None:
        send_whatsapp_message(group_id, reply)
        return {"status": "command handled"}
    if message_type == "quotedMessage":
        quoted_data = message_data.get("quotedMessage", {})
        quoted_sender = quoted_data.get("participant")
        quoted_text = quoted_data.get("textMessageData", {}).get("textMessage", "")
        if quoted_sender == whatsapp_id:
            effective_type = "self_quote"

    xp_awarded = award_xp(db, member, effective_type)

    now = datetime.utcnow()
    db.add(Message(
        whatsapp_message_id=whatsapp_message_id,
        member_id=member.id,
        group_id=group_id,
        message_type=message_type,
        sent_at=now,
        hour_of_day=now.hour,
        day_of_week=now.weekday(),
        xp_earned=xp_awarded
    ))
    db.commit()

    if message_type == "quotedMessage":
        print(
            f"[{message_type}] {sender_name} ({whatsapp_id}) in {group_id}: \"{text}\" (replying to: \"{quoted_text}\") | +{xp_awarded} XP | total: {member.xp}")
    else:
        print(
            f"[{message_type}] {sender_name} ({whatsapp_id}) in {group_id}: {text} | +{xp_awarded} XP | total: {member.xp}")

    return {"status": "received"}

def deduct_xp_for_deletion(db, whatsapp_message_id: str):
    original = db.query(Message).filter(
        Message.whatsapp_message_id == whatsapp_message_id
    ).first()

    if not original:
        return

    # Mark as deleted so it stops counting in message totals
    original.is_spam = True

    if original.xp_earned == 0:
        db.commit()
        return

    member = db.query(Member).filter(Member.id == original.member_id).first()
    if not member:
        db.commit()
        return

    clawed_back = original.xp_earned
    member.xp = max(0, member.xp - clawed_back)
    db.add(XPTransaction(
        member_id=member.id,
        amount=-clawed_back,
        reason="spam_penalty"
    ))
    original.xp_earned = 0
    db.commit()

    print(f"XP CLAWED BACK: -{clawed_back} from {member.name} | new total: {member.xp}")


