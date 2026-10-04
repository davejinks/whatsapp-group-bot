from datetime import datetime, timedelta
from sqlalchemy import func
from commands.router import command
from commands.leaderboard_cmd import TOP_N, count_messages, format_row
from models import Member, XPTransaction

# Lagos is UTC+1 all year (no daylight saving)
LAGOS_OFFSET = timedelta(hours=1)


def get_period_starts():
    """Return (week_start, month_start) in UTC, based on Lagos midnight."""
    now_lagos = datetime.utcnow() + LAGOS_OFFSET
    today_start = now_lagos.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())  # Monday
    month_start = today_start.replace(day=1)
    return week_start - LAGOS_OFFSET, month_start - LAGOS_OFFSET


def get_period_top(db, group_id, since):
    """Top members by XP earned since a given time: (id, name, xp) rows."""
    return (
        db.query(Member.id, Member.name, func.sum(XPTransaction.amount))
        .join(XPTransaction, XPTransaction.member_id == Member.id)
        .filter(
            Member.group_id == group_id,
            Member.is_banned.is_(False),
            XPTransaction.created_at >= since,
        )
        .group_by(Member.id, Member.name)
        .having(func.sum(XPTransaction.amount) > 0)
        .order_by(func.sum(XPTransaction.amount).desc())
        .limit(TOP_N)
        .all()
    )


def format_board(db, title, rows, since=None):
    lines = [title]

    if not rows:
        lines.append("No XP earned yet.")

    counts = count_messages(db, [r[0] for r in rows], since)

    for position, (member_id, name, xp) in enumerate(rows, start=1):
        lines.append(format_row(position, name, xp, counts.get(member_id, 0)))

    return "\n".join(lines)

@command("top-10")
@command("top10")
def handle_top10(args, member, db):
    group_id = member.group_id
    week_start, month_start = get_period_starts()

    all_time = (
        db.query(Member.id, Member.name, Member.xp)
        .filter(
            Member.group_id == group_id,
            Member.is_banned.is_(False),
            Member.xp > 0,
        )
        .order_by(Member.xp.desc(), Member.join_date.asc())
        .limit(TOP_N)
        .all()
    )
    weekly = get_period_top(db, group_id, week_start)
    monthly = get_period_top(db, group_id, month_start)

    sections = [
        "🏅 *Top 10 Rankings*",
        format_board(db, "🏆 *All Time*", all_time),
        format_board(db, "📅 *This Week*", weekly, since=week_start),
        format_board(db, "🗓️ *This Month*", monthly, since=month_start),
    ]
    return "\n\n".join(sections)