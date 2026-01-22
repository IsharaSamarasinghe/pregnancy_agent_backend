from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from database.db import SessionLocal
from models.user import User
from models.pregnancy import Pregnancy
from schemas.auth import SignupRequest, LoginRequest

router = APIRouter(prefix="/auth", tags=["Auth"])
pwd_context = CryptContext(schemes=["bcrypt"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(p): return pwd_context.hash(p[:72])
def verify_password(p, h): return pwd_context.verify(p[:72], h)

@router.post("/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        height_cm=data.height_cm,
        existing_children=data.existing_children,
        previous_pregnancies=data.previous_pregnancies
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    pregnancy = Pregnancy(
        user_id=user.id,
        current_week=data.pregnancy_week,
        due_date_calculated=data.expected_due_date
    )
    db.add(pregnancy)
    db.commit()

    return {"message": "Signup successful", "user_id": user.id}

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"message": "Login successful", "user_id": user.id}
