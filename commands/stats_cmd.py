from collections import Counter
from datetime import timedelta

from sqlalchemy import func, or_, and_

from commands.router import command
from commands.leaderboard_cmd import NOT_COUNTED_TYPES
from models import Member, Message, TriviaSession

# Lagos is UTC+1 all year (no daylight saving). sent_at is saved in UTC.
LAGOS_OFFSET = timedelta(hours=1)

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]

# Green API message type -> label shown in the breakdown
TYPE_LABELS = {
    "textMessage": "Text",
    "extendedTextMessage": "Text",
    "stickerMessage": "Stickers",
    "audioMessage": "Voice notes",
    "imageMessage": "Images",
    "videoMessage": "Videos",
    "documentMessage": "Documents",
    "quotedMessage": "Replies",
}

BREAKDOWN_ORDER = ["Text", "Stickers", "Voice notes", "Images",
                   "Videos", "Documents", "Replies", "Other"]


def get_counted_messages(db, member):
    """This member's (message_type, sent_at) rows, using the same
    counting rules as /leaderboard (no spam/deleted, no reactions/edits)."""
    return (
        db.query(Message.message_type, Message.sent_at)
        .filter(
            Message.member_id == member.id,
            Message.is_spam.is_(False),
            Message.message_type.not_in(NOT_COUNTED_TYPES),
        )
        .all()
    )


def get_rank(db, member):
    """Return (rank, total_members), ordered the same way as /leaderboard."""
    group_filter = and_(
        Member.group_id == member.group_id,
        Member.is_banned.is_(False),
    )

    ahead = (
        db.query(func.count(Member.id))
        .filter(
            group_filter,
            or_(
                Member.xp > member.xp,
                and_(Member.xp == member.xp, Member.join_date < member.join_date),
            ),
        )
        .scalar()
    )
    total = db.query(func.count(Member.id)).filter(group_filter).scalar()
    return ahead + 1, total


def get_trivia_rank(db, member):
    """Return (wins, rank). Rank is None if the member has no wins yet.
    Members with the same number of wins share a rank."""
    rows = (
        db.query(TriviaSession.winner_id, func.count(TriviaSession.id))
        .join(Member, Member.id == TriviaSession.winner_id)
        .filter(
            TriviaSession.group_id == member.group_id,
            Member.is_banned.is_(False),
        )
        .group_by(TriviaSession.winner_id)
        .all()
    )
    wins_by_member = dict(rows)

    my_wins = wins_by_member.get(member.id, 0)
    if my_wins == 0:
        return 0, None

    better = sum(1 for wins in wins_by_member.values() if wins > my_wins)
    return my_wins, better + 1


def build_breakdown(rows):
    """Tally messages by friendly label, e.g. {"Text": 80, "Stickers": 30}."""
    counts = Counter()
    for message_type, _ in rows:
        counts[TYPE_LABELS.get(message_type, "Other")] += 1
    return counts


def hour_label(hour):
    """18 -> '6 PM – 7 PM'"""
    def fmt(h):
        return f"{h % 12 or 12} {'AM' if h < 12 else 'PM'}"
    return f"{fmt(hour)} – {fmt((hour + 1) % 24)}"


def activity_summary(rows):
    """Return (days_active, busiest_hour, busiest_weekday) in Lagos time."""
    local_times = [sent_at + LAGOS_OFFSET for _, sent_at in rows]
    days_active = len({t.date() for t in local_times})
    top_hour = Counter(t.hour for t in local_times).most_common(1)[0][0]
    top_day = Counter(t.weekday() for t in local_times).most_common(1)[0][0]
    return days_active, top_hour, top_day


@command("mystats")
def handle_mystats(args, member, db):
    rows = get_counted_messages(db, member)

    if not rows:
        return (f"📊 *Stats for {member.name}*\n\n"
                "You haven't sent any messages yet. Start chatting!")

    rank, total_members = get_rank(db, member)
    trivia_wins, trivia_rank = get_trivia_rank(db, member)
    breakdown = build_breakdown(rows)
    days_active, top_hour, top_day = activity_summary(rows)

    if trivia_rank is None:
        trivia_line = "🧠 Trivia: no wins yet"
    else:
        word = "win" if trivia_wins == 1 else "wins"
        trivia_line = f"🧠 Trivia: {trivia_wins} {word} · Rank #{trivia_rank}"

    lines = [
        f"📊 *Stats for {member.name}*",
        "",
        f"⚡ XP: {member.xp}  |  Rank: #{rank} of {total_members}",
        trivia_line,
        f"💬 Total messages: {len(rows)}",
        "",
        "*Message breakdown*",
    ]

    for label in BREAKDOWN_ORDER:
        if breakdown[label]:
            lines.append(f"• {label}: {breakdown[label]}")

    lines += [
        "",
        f"📅 Days active: {days_active}",
        f"🕐 Most active hour: {hour_label(top_hour)}",
        f"📆 Most active day: {DAY_NAMES[top_day]}",
    ]

    return "\n".join(lines)