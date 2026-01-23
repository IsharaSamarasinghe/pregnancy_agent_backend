from pydantic import BaseModel
from datetime import date
from typing import List, Optional

class TrackerSaveRequest(BaseModel):
    user_id: int
    water_glasses: int
    sleep_hours: float
    kicks: int
    symptoms: List[str] = []
    log_date: Optional[date] = None  # if not sent, backend uses today
