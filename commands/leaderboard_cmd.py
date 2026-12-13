from sqlalchemy import func
from commands.router import command
from models import Member, Message

# TOP_N is no longer used here, but /top10 imports it from this file
TOP_N = 10
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

# Message types that don't count as "a message sent"
NOT_COUNTED_TYPES = ["reactionMessage", "editedMessage"]


def count_messages(db, member_ids, since=None):
    """Return {member_id: message_count}, skipping deleted messages."""
    query = (
        db.query(Message.member_id, func.count(Message.id))
        .filter(
            Message.member_id.in_(member_ids),
            Message.is_spam.is_(False),
            Message.message_type.not_in(NOT_COUNTED_TYPES),
        )
    )
    if since is not None:
        query = query.filter(Message.sent_at >= since)
    return dict(query.group_by(Message.member_id).all())


def msg_label(count):
    word = "message" if count == 1 else "messages"
    return f"{count} {word}"


def format_row(position, name, xp, msgs):
    prefix = MEDALS.get(position, f"{position}.")
    return f"{prefix} {name} — {xp} XP · {msg_label(msgs)}"


@command("leaderboard")
def handle_leaderboard(args, member, db):
    # Everyone in this group who isn't banned, highest XP first
    all_members = (
        db.query(Member)
        .filter(
            Member.group_id == member.group_id,
            Member.is_banned.is_(False),
        )
        .order_by(Member.xp.desc(), Member.join_date.asc())
        .all()
    )

    if not all_members:
        return "No one has joined yet. Start chatting!"

    # One query to get message totals for everybody
    counts = count_messages(db, [m.id for m in all_members])

    lines = [f"🏆 *Leaderboard — Everyone ({len(all_members)} members)*", ""]

    for position, m in enumerate(all_members, start=1):
        lines.append(format_row(position, m.name, m.xp, counts.get(m.id, 0)))
        lines.append("")

    return "\n".join(lines).strip()