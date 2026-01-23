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
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    # ✅ validate week
    if data.pregnancy_week < 1 or data.pregnancy_week > 40:
        raise HTTPException(status_code=400, detail="pregnancy_week must be 1..40")

    try:
        # ✅ ONE TRANSACTION: if pregnancy insert fails -> user also won't be saved
        with db.begin():
            # create user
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
            db.flush()  # ✅ get user.id without committing

            # derive LMP (last_period_date)
            current_week = int(data.pregnancy_week)
            due_date = data.expected_due_date
            derived_lmp = due_date - timedelta(weeks=(40 - current_week))

            # create pregnancy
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

        # if we get here, transaction committed successfully
        return {
            "message": "Signup successful",
            "user_id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "height_cm": float(user.height_cm),
            "pregnancy_week": current_week,
            "expected_due_date": str(due_date),
            "previous_pregnancies": user.previous_pregnancies,
            "existing_children": user.existing_children
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Signup failed: {str(e)}")


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    pregnancy = (
        db.query(Pregnancy)
        .filter(Pregnancy.user_id == user.id, Pregnancy.is_active == True)
        .order_by(Pregnancy.id.desc())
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
