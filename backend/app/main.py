import json
from datetime import datetime, timedelta
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from .config import settings
from .database import engine, get_db
from . import models, schemas


def _serialize_photo_urls(photo_urls: List[str]) -> str:
    return json.dumps(photo_urls)


def _deserialize_photo_urls(raw: str) -> List[str]:
    if not raw:
        return []
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return [str(item) for item in data]
    except json.JSONDecodeError:
        return []
    return []


app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def on_startup() -> None:
    models.Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/households", response_model=schemas.HouseholdOut)
def create_household(
    payload: schemas.HouseholdCreate,
    db: Session = Depends(get_db),
):
    existing = db.query(models.User).filter_by(email=payload.parent_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists.")

    household = models.Household(name=payload.name, timezone=payload.timezone)
    db.add(household)
    db.commit()
    db.refresh(household)

    parent = models.User(
        household_id=household.id,
        name=payload.parent_name,
        email=payload.parent_email,
        role=models.RoleEnum.parent,
    )
    db.add(parent)

    trial_start = datetime.utcnow()
    trial_end = trial_start + timedelta(days=settings.trial_days)
    subscription = models.Subscription(
        household_id=household.id,
        status=models.SubscriptionStatus.trialing,
        trial_start=trial_start,
        trial_end=trial_end,
        current_period_end=trial_end,
        price_usd=settings.subscription_price_usd,
    )
    db.add(subscription)
    db.commit()
    db.refresh(household)
    return household


@app.get("/households/{household_id}", response_model=schemas.HouseholdOut)
def get_household(household_id: int, db: Session = Depends(get_db)):
    household = (
        db.query(models.Household).filter_by(id=household_id).first()
    )
    if not household:
        raise HTTPException(status_code=404, detail="Household not found.")
    return household


@app.get("/households/{household_id}/users", response_model=List[schemas.UserOut])
def list_household_users(household_id: int, db: Session = Depends(get_db)):
    return db.query(models.User).filter_by(household_id=household_id).all()


@app.post("/users", response_model=schemas.UserOut)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    household = (
        db.query(models.Household).filter_by(id=payload.household_id).first()
    )
    if not household:
        raise HTTPException(status_code=404, detail="Household not found.")

    existing = db.query(models.User).filter_by(email=payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists.")

    user = models.User(
        household_id=payload.household_id,
        name=payload.name,
        email=payload.email,
        role=models.RoleEnum(payload.role),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/chores", response_model=schemas.ChoreOut)
def create_chore(payload: schemas.ChoreCreate, db: Session = Depends(get_db)):
    household = (
        db.query(models.Household).filter_by(id=payload.household_id).first()
    )
    if not household:
        raise HTTPException(status_code=404, detail="Household not found.")

    chore = models.Chore(
        household_id=payload.household_id,
        title=payload.title,
        description=payload.description,
        reward_tokens=payload.reward_tokens,
        deadline_at=payload.deadline_at,
        criteria=payload.criteria,
        created_by_user_id=payload.created_by_user_id,
    )
    db.add(chore)
    db.commit()
    db.refresh(chore)
    return chore


@app.get("/households/{household_id}/chores", response_model=List[schemas.ChoreOut])
def list_chores(household_id: int, db: Session = Depends(get_db)):
    return db.query(models.Chore).filter_by(household_id=household_id).all()


@app.post("/assignments", response_model=schemas.AssignmentOut)
def create_assignment(
    payload: schemas.AssignmentCreate, db: Session = Depends(get_db)
):
    chore = db.query(models.Chore).filter_by(id=payload.chore_id).first()
    if not chore:
        raise HTTPException(status_code=404, detail="Chore not found.")

    kid = db.query(models.User).filter_by(id=payload.kid_id).first()
    if not kid or kid.role != models.RoleEnum.child:
        raise HTTPException(status_code=400, detail="Kid not found.")

    assignment = models.Assignment(
        chore_id=payload.chore_id,
        kid_id=payload.kid_id,
        due_at=payload.due_at or chore.deadline_at,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@app.post("/submissions", response_model=schemas.SubmissionOut)
def create_submission(
    payload: schemas.SubmissionCreate, db: Session = Depends(get_db)
):
    assignment = (
        db.query(models.Assignment).filter_by(id=payload.assignment_id).first()
    )
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found.")

    assignment.status = models.AssignmentStatus.submitted
    assignment.submitted_at = datetime.utcnow()

    submission = models.Submission(
        assignment_id=payload.assignment_id,
        note=payload.note,
        photo_urls=_serialize_photo_urls(payload.photo_urls),
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    return schemas.SubmissionOut(
        id=submission.id,
        assignment_id=submission.assignment_id,
        note=submission.note,
        photo_urls=_deserialize_photo_urls(submission.photo_urls),
        ai_status=submission.ai_status,
        ai_confidence=submission.ai_confidence,
        ai_explanation=submission.ai_explanation,
        created_at=submission.created_at,
    )


@app.post(
    "/assignments/{assignment_id}/review",
    response_model=schemas.AssignmentOut,
)
def review_assignment(
    assignment_id: int,
    payload: schemas.ReviewCreate,
    db: Session = Depends(get_db),
):
    assignment = db.query(models.Assignment).filter_by(id=assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found.")

    chore = db.query(models.Chore).filter_by(id=assignment.chore_id).first()
    if not chore:
        raise HTTPException(status_code=404, detail="Chore not found.")

    assignment.reviewed_at = datetime.utcnow()
    if payload.decision == "approve":
        assignment.status = models.AssignmentStatus.approved
        ledger_entry = models.TokenLedger(
            household_id=chore.household_id,
            user_id=assignment.kid_id,
            delta=chore.reward_tokens,
            reason=f"Chore approved: {chore.title}",
        )
        db.add(ledger_entry)
    else:
        assignment.status = models.AssignmentStatus.rejected

    db.commit()
    db.refresh(assignment)
    return assignment


@app.get("/users/{user_id}/tokens", response_model=schemas.TokenBalanceOut)
def get_token_balance(user_id: int, db: Session = Depends(get_db)):
    ledger = db.query(models.TokenLedger).filter_by(user_id=user_id).all()
    balance = sum(entry.delta for entry in ledger)
    return schemas.TokenBalanceOut(user_id=user_id, balance=balance, ledger=ledger)


@app.post("/shop/items", response_model=schemas.ShopItemOut)
def create_shop_item(
    payload: schemas.ShopItemCreate, db: Session = Depends(get_db)
):
    household = (
        db.query(models.Household).filter_by(id=payload.household_id).first()
    )
    if not household:
        raise HTTPException(status_code=404, detail="Household not found.")

    item = models.ShopItem(
        household_id=payload.household_id,
        name=payload.name,
        description=payload.description,
        price_tokens=payload.price_tokens,
        stock=payload.stock,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get(
    "/households/{household_id}/shop/items",
    response_model=List[schemas.ShopItemOut],
)
def list_shop_items(household_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.ShopItem)
        .filter_by(household_id=household_id)
        .all()
    )


@app.post("/shop/purchases", response_model=schemas.PurchaseOut)
def create_purchase(
    payload: schemas.PurchaseCreate, db: Session = Depends(get_db)
):
    item = db.query(models.ShopItem).filter_by(id=payload.item_id).first()
    if not item or not item.is_active:
        raise HTTPException(status_code=404, detail="Item not found.")

    user = db.query(models.User).filter_by(id=payload.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    if item.stock is not None and item.stock <= 0:
        raise HTTPException(status_code=400, detail="Item out of stock.")

    ledger = db.query(models.TokenLedger).filter_by(user_id=payload.user_id).all()
    balance = sum(entry.delta for entry in ledger)
    if balance < item.price_tokens:
        raise HTTPException(status_code=400, detail="Insufficient tokens.")

    purchase = models.Purchase(
        item_id=payload.item_id,
        user_id=payload.user_id,
        status=models.PurchaseStatus.requested,
    )
    db.add(purchase)

    spend_entry = models.TokenLedger(
        household_id=user.household_id,
        user_id=payload.user_id,
        delta=-item.price_tokens,
        reason=f"Shop purchase: {item.name}",
    )
    db.add(spend_entry)

    if item.stock is not None:
        item.stock -= 1

    db.commit()
    db.refresh(purchase)
    return purchase


@app.get("/users/{user_id}/purchases", response_model=List[schemas.PurchaseOut])
def list_purchases(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.Purchase).filter_by(user_id=user_id).all()


@app.get(
    "/households/{household_id}/subscription",
    response_model=schemas.SubscriptionOut,
)
def get_subscription(household_id: int, db: Session = Depends(get_db)):
    subscription = (
        db.query(models.Subscription)
        .filter_by(household_id=household_id)
        .first()
    )
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found.")
    return subscription
