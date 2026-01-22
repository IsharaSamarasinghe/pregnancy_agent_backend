from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional

class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    height_cm: float
    pregnancy_week: int
    expected_due_date: date
    previous_pregnancies: Optional[int] = 0
    existing_children: Optional[int] = 0

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
