from sqlalchemy import Column, Integer, ForeignKey, String, Text
from database.db import Base

class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id = Column(Integer, primary_key=True)
    health_log_id = Column(Integer, ForeignKey("health_logs.id"), nullable=False)

    symptom_name = Column(String(100), nullable=False)
    severity = Column(Integer, default=3)
    duration_minutes = Column(Integer)
    notes = Column(Text)
