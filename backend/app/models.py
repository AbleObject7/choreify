import enum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from .database import Base


class RoleEnum(str, enum.Enum):
    parent = "parent"
    child = "child"


class AssignmentStatus(str, enum.Enum):
    assigned = "assigned"
    submitted = "submitted"
    approved = "approved"
    rejected = "rejected"


class PurchaseStatus(str, enum.Enum):
    requested = "requested"
    approved = "approved"
    fulfilled = "fulfilled"
    rejected = "rejected"


class SubscriptionStatus(str, enum.Enum):
    trialing = "trialing"
    active = "active"
    past_due = "past_due"
    expired = "expired"


class Household(Base):
    __tablename__ = "households"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    timezone = Column(String, default="UTC")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    users = relationship(
        "User", back_populates="household", cascade="all, delete-orphan"
    )
    chores = relationship(
        "Chore", back_populates="household", cascade="all, delete-orphan"
    )
    shop_items = relationship(
        "ShopItem", back_populates="household", cascade="all, delete-orphan"
    )
    subscription = relationship(
        "Subscription", back_populates="household", uselist=False
    )


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    role = Column(Enum(RoleEnum), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    household = relationship("Household", back_populates="users")
    assignments = relationship("Assignment", back_populates="kid")
    token_entries = relationship("TokenLedger", back_populates="user")
    purchases = relationship("Purchase", back_populates="user")


class Chore(Base):
    __tablename__ = "chores"

    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, default="")
    reward_tokens = Column(Integer, default=0)
    deadline_at = Column(DateTime, nullable=True)
    criteria = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    household = relationship("Household", back_populates="chores")
    assignments = relationship(
        "Assignment", back_populates="chore", cascade="all, delete-orphan"
    )


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True)
    chore_id = Column(Integer, ForeignKey("chores.id"), nullable=False)
    kid_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(AssignmentStatus), default=AssignmentStatus.assigned)
    due_at = Column(DateTime, nullable=True)
    submitted_at = Column(DateTime, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)

    chore = relationship("Chore", back_populates="assignments")
    kid = relationship("User", back_populates="assignments")
    submission = relationship(
        "Submission", back_populates="assignment", uselist=False
    )


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    note = Column(Text, default="")
    photo_urls = Column(Text, default="[]")
    ai_status = Column(String, default="needs_review")
    ai_confidence = Column(Float, default=0.0)
    ai_explanation = Column(Text, default="")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    assignment = relationship("Assignment", back_populates="submission")


class TokenLedger(Base):
    __tablename__ = "token_ledger"

    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    delta = Column(Integer, nullable=False)
    reason = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="token_entries")


class ShopItem(Base):
    __tablename__ = "shop_items"

    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    price_tokens = Column(Integer, nullable=False)
    stock = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    household = relationship("Household", back_populates="shop_items")
    purchases = relationship("Purchase", back_populates="item")


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("shop_items.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(PurchaseStatus), default=PurchaseStatus.requested)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    item = relationship("ShopItem", back_populates="purchases")
    user = relationship("User", back_populates="purchases")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    status = Column(
        Enum(SubscriptionStatus), default=SubscriptionStatus.trialing
    )
    trial_start = Column(DateTime, nullable=True)
    trial_end = Column(DateTime, nullable=True)
    current_period_end = Column(DateTime, nullable=True)
    price_usd = Column(Integer, default=17)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    household = relationship("Household", back_populates="subscription")
