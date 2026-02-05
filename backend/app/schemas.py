from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class HouseholdCreate(BaseModel):
    name: str
    timezone: str = "UTC"
    parent_name: str
    parent_email: str


class SubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str
    trial_start: Optional[datetime] = None
    trial_end: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    price_usd: int


class HouseholdOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    timezone: str
    created_at: datetime
    subscription: Optional[SubscriptionOut] = None


class UserCreate(BaseModel):
    household_id: int
    name: str
    email: str
    role: str = Field(pattern="^(parent|child)$")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    household_id: int
    name: str
    email: str
    role: str
    created_at: datetime


class ChoreCreate(BaseModel):
    household_id: int
    title: str
    description: str = ""
    reward_tokens: int = 0
    deadline_at: Optional[datetime] = None
    criteria: str = ""
    created_by_user_id: Optional[int] = None


class ChoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    household_id: int
    title: str
    description: str
    reward_tokens: int
    deadline_at: Optional[datetime] = None
    criteria: str
    is_active: bool
    created_by_user_id: Optional[int] = None
    created_at: datetime


class AssignmentCreate(BaseModel):
    chore_id: int
    kid_id: int
    due_at: Optional[datetime] = None


class AssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    chore_id: int
    kid_id: int
    status: str
    due_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None


class SubmissionCreate(BaseModel):
    assignment_id: int
    note: str = ""
    photo_urls: List[str] = Field(default_factory=list)


class SubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    assignment_id: int
    note: str
    photo_urls: List[str]
    ai_status: str
    ai_confidence: float
    ai_explanation: str
    created_at: datetime


class ReviewCreate(BaseModel):
    decision: str = Field(pattern="^(approve|reject)$")
    note: str = ""


class TokenLedgerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    household_id: int
    user_id: int
    delta: int
    reason: str
    created_at: datetime


class TokenBalanceOut(BaseModel):
    user_id: int
    balance: int
    ledger: List[TokenLedgerOut]


class ShopItemCreate(BaseModel):
    household_id: int
    name: str
    description: str = ""
    price_tokens: int
    stock: Optional[int] = None


class ShopItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    household_id: int
    name: str
    description: str
    price_tokens: int
    stock: Optional[int] = None
    is_active: bool
    created_at: datetime


class PurchaseCreate(BaseModel):
    item_id: int
    user_id: int


class PurchaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    user_id: int
    status: str
    created_at: datetime
