from sqlalchemy import Column, Integer, ForeignKey, TIME
from database.db import Base

class WaterLog(Base):
    __tablename__ = "water_logs"

    id = Column(Integer, primary_key=True)
    health_log_id = Column(Integer, ForeignKey("health_logs.id"), nullable=False)

    glasses = Column(Integer, default=0)
    logged_at = Column(TIME)
