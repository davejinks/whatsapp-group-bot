"""
models.py - All database table definitions

Each class represents a table; each attribute represents a column.
Base lives here (not in database.py) - database.py imports it from here.
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import secrets
import string

Base = declarative_base()


def generate_id(length: int = 8) -> str:
    """
    Generate an 8-character alphanumeric ID using a cryptographically
    secure random source (secrets, not random) since IDs may be exposed
    in API responses and shouldn't be guessable.
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


class Member(Base):
    __tablename__ = "members"

    id = Column(String(8), primary_key=True, default=generate_id)
    whatsapp_id = Column(String, unique=True, nullable=False, index=True)
    group_id = Column(String, nullable=False, index=True)
    name = Column(String, nullable=False)

    xp = Column(Integer, default=0, nullable=False)
    level = Column(Integer, default=1, nullable=False)
    coins = Column(Integer, default=0, nullable=False)
    reputation = Column(Integer, default=0, nullable=False)

    streak = Column(Integer, default=0, nullable=False)
    longest_streak = Column(Integer, default=0, nullable=False)

    last_active = Column(DateTime, default=datetime.utcnow)
    join_date = Column(DateTime, default=datetime.utcnow)

    is_banned = Column(Boolean, default=False, nullable=False)

    # Relationships
    messages = relationship("Message", back_populates="member", cascade="all, delete-orphan")
    xp_transactions = relationship("XPTransaction", back_populates="member", cascade="all, delete-orphan")
    member_achievements = relationship("MemberAchievement", back_populates="member")
    inventory_items = relationship("MemberInventory", back_populates="member")
    clan_memberships = relationship("ClanMember", back_populates="member")

    def __repr__(self):
        return f"<Member(name='{self.name}', xp={self.xp}, level={self.level})>"


class Message(Base):
    __tablename__ = "messages"

    id = Column(String(8), primary_key=True, default=generate_id)
    whatsapp_message_id = Column(String, unique=True, index=True, nullable=True)
    member_id = Column(String(8), ForeignKey("members.id"), nullable=False, index=True)
    group_id = Column(String, nullable=False, index=True)
    message_type = Column(String, nullable=False, default="text")
    sent_at = Column(DateTime, default=datetime.utcnow, index=True)
    hour_of_day = Column(Integer)
    day_of_week = Column(Integer)
    xp_earned = Column(Integer, default=0, nullable=False)
    is_spam = Column(Boolean, default=False, nullable=False)

    member = relationship("Member", back_populates="messages")

class XPTransaction(Base):
    __tablename__ = "xp_transactions"

    id = Column(String(8), primary_key=True, default=generate_id)
    member_id = Column(String(8), ForeignKey("members.id"), nullable=False, index=True)
    amount = Column(Integer, nullable=False)
    reason = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    member = relationship("Member", back_populates="xp_transactions")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(String(8), primary_key=True, default=generate_id)
    name = Column(String, nullable=False, unique=True)
    description = Column(String)
    badge_emoji = Column(String)
    requirement_type = Column(String, nullable=False)
    requirement_value = Column(Integer, nullable=False)
    xp_reward = Column(Integer, default=0, nullable=False)

    member_achievements = relationship("MemberAchievement", back_populates="achievement")


class MemberAchievement(Base):
    __tablename__ = "member_achievements"

    id = Column(String(8), primary_key=True, default=generate_id)
    member_id = Column(String(8), ForeignKey("members.id"), nullable=False, index=True)
    achievement_id = Column(String(8), ForeignKey("achievements.id"), nullable=False, index=True)
    earned_at = Column(DateTime, default=datetime.utcnow)

    member = relationship("Member", back_populates="member_achievements")
    achievement = relationship("Achievement", back_populates="member_achievements")


class EconomyItem(Base):
    __tablename__ = "economy_items"

    id = Column(String(8), primary_key=True, default=generate_id)
    name = Column(String, nullable=False, unique=True)
    emoji = Column(String)
    price_coins = Column(Integer, nullable=False)
    effect_type = Column(String, nullable=False)
    effect_value = Column(Float, default=1.0)
    duration_minutes = Column(Integer, default=0, nullable=False)
    is_rare = Column(Boolean, default=False, nullable=False)

    inventory_items = relationship("MemberInventory", back_populates="item")


class MemberInventory(Base):
    __tablename__ = "member_inventory"

    id = Column(String(8), primary_key=True, default=generate_id)
    member_id = Column(String(8), ForeignKey("members.id"), nullable=False, index=True)
    item_id = Column(String(8), ForeignKey("economy_items.id"), nullable=False, index=True)
    acquired_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=False, nullable=False)

    member = relationship("Member", back_populates="inventory_items")
    item = relationship("EconomyItem", back_populates="inventory_items")


class Clan(Base):
    __tablename__ = "clans"

    id = Column(String(8), primary_key=True, default=generate_id)
    name = Column(String, nullable=False, unique=True)
    emoji = Column(String, default="🏰")
    group_id = Column(String, nullable=False, index=True)
    leader_id = Column(String(8), ForeignKey("members.id"), nullable=False)
    total_xp = Column(Integer, default=0, nullable=False)
    level = Column(Integer, default=1, nullable=False)
    wins = Column(Integer, default=0, nullable=False)
    losses = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    leader = relationship("Member", foreign_keys=[leader_id])
    members = relationship("ClanMember", back_populates="clan", cascade="all, delete-orphan")


class ClanMember(Base):
    __tablename__ = "clan_members"

    id = Column(String(8), primary_key=True, default=generate_id)
    clan_id = Column(String(8), ForeignKey("clans.id"), nullable=False, index=True)
    member_id = Column(String(8), ForeignKey("members.id"), nullable=False, index=True)
    role = Column(String, default="member", nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    contribution_xp = Column(Integer, default=0, nullable=False)

    clan = relationship("Clan", back_populates="members")
    member = relationship("Member", back_populates="clan_memberships")


class ClanWar(Base):
    __tablename__ = "clan_wars"

    id = Column(String(8), primary_key=True, default=generate_id)
    group_id = Column(String, nullable=False, index=True)
    clan_a_id = Column(String(8), ForeignKey("clans.id"), nullable=False)
    clan_b_id = Column(String(8), ForeignKey("clans.id"), nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    winner_clan_id = Column(String(8), ForeignKey("clans.id"), nullable=True)
    status = Column(String, default="active", nullable=False)


class TriviaQuestion(Base):
    __tablename__ = "trivia_questions"

    id = Column(String(8), primary_key=True, default=generate_id)
    category = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)
    question = Column(String, nullable=False)
    correct_answer = Column(String, nullable=False)
    wrong_answers = Column(String, nullable=False)
    generated_by_ai = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class TriviaSession(Base):
    __tablename__ = "trivia_sessions"

    id = Column(String(8), primary_key=True, default=generate_id)
    group_id = Column(String, nullable=False, index=True)
    question_id = Column(String(8), ForeignKey("trivia_questions.id"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    winner_id = Column(String(8), ForeignKey("members.id"), nullable=True)
    status = Column(String, default="active", nullable=False)


class WrappedSnapshot(Base):
    __tablename__ = "wrapped_snapshots"

    id = Column(String(8), primary_key=True, default=generate_id)
    group_id = Column(String, nullable=False, index=True)
    period_type = Column(String, nullable=False)
    period_label = Column(String, nullable=False)
    data = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)