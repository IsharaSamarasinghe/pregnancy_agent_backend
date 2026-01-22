from sqlalchemy import Column, Integer, String, Date, Boolean, DECIMAL, TIMESTAMP
from database.db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    date_of_birth = Column(Date)
    height_cm = Column(DECIMAL(5, 2), nullable=False)
    existing_children = Column(Integer, default=0)
    previous_pregnancies = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
