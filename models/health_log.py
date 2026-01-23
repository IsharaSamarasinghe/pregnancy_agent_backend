from sqlalchemy import Column, Integer, Date, ForeignKey, String, Text, TIMESTAMP
from database.db import Base

class HealthLog(Base):
    __tablename__ = "health_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pregnancy_id = Column(Integer, ForeignKey("pregnancies.id"), nullable=False)

    log_date = Column(Date, nullable=False)

    overall_feeling = Column(String(20))
    daily_notes = Column(Text)

    created_at = Column(TIMESTAMP)
