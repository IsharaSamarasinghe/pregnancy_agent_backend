from sqlalchemy import Column, Integer, ForeignKey, DECIMAL, TIME, Text
from database.db import Base

class SleepLog(Base):
    __tablename__ = "sleep_logs"

    id = Column(Integer, primary_key=True)
    health_log_id = Column(Integer, ForeignKey("health_logs.id"), nullable=False)

    hours = Column(DECIMAL(4, 2))
    bedtime = Column(TIME)
    wakeup_time = Column(TIME)
    quality_rating = Column(Integer)
    interruptions = Column(Integer, default=0)
    notes = Column(Text)
