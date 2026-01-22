from sqlalchemy import Column, Integer, Date, Boolean, ForeignKey
from database.db import Base

class Pregnancy(Base):
    __tablename__ = "pregnancies"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    last_period_date = Column(Date, nullable=False)
    due_date_calculated = Column(Date, nullable=False)
    current_week = Column(Integer, nullable=False)
    pregnancy_number = Column(Integer, default=1)
    has_complications = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
