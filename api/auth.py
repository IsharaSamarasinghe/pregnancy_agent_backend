from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import timedelta

from database.db import SessionLocal
from models.user import User
from models.pregnancy import Pregnancy
from schemas.auth import SignupRequest, LoginRequest

router = APIRouter(prefix="/auth", tags=["Auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_password(p: str) -> str:
    return pwd_context.hash(p)


def verify_password(p: str, h: str) -> bool:
    return pwd_context.verify(p, h)


@router.post("/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    # Check existing email
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    try:
        # 1) Create user
        user = User(
            email=data.email,
            password_hash=hash_password(data.password),
            full_name=data.full_name,
            height_cm=data.height_cm,
            existing_children=data.existing_children or 0,
            previous_pregnancies=data.previous_pregnancies or 0,
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # 2) Create pregnancy (your DB requires last_period_date NOT NULL)
        # Derive last_period_date from due date + current week (approx)
        # Week is counted from LMP. Example: week 16 => 16 weeks since LMP
        # LMP = due_date - (40 - current_week) weeks
        current_week = data.pregnancy_week
        due_date = data.expected_due_date
        derived_lmp = due_date - timedelta(weeks=(40 - current_week))

        pregnancy = Pregnancy(
            user_id=user.id,
            last_period_date=derived_lmp,
            due_date_calculated=due_date,
            current_week=current_week,
            pregnancy_number=1,
            has_complications=False,
            is_active=True
        )
        db.add(pregnancy)
        db.commit()

        return {"message": "Signup successful", "user_id": user.id}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Signup failed: {str(e)}")


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # get latest pregnancy (active first, newest first)
    pregnancy = (
        db.query(Pregnancy)
        .filter(Pregnancy.user_id == user.id)
        .order_by(Pregnancy.is_active.desc(), Pregnancy.id.desc())
        .first()
    )

    return {
        "message": "Login successful",
        "user_id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "height_cm": float(user.height_cm),
        "pregnancy_week": pregnancy.current_week if pregnancy else None,
        "expected_due_date": str(pregnancy.due_date_calculated) if pregnancy else None,
        "previous_pregnancies": user.previous_pregnancies,
        "existing_children": user.existing_children
    }
