from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from database.db import SessionLocal
from models.pregnancy import Pregnancy
from models.health_log import HealthLog
from models.water_log import WaterLog
from models.sleep_log import SleepLog
from models.symptom_log import SymptomLog
from schemas.tracker import TrackerSaveRequest

router = APIRouter(prefix="/tracker", tags=["Tracker"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/save")
def save_tracker(payload: TrackerSaveRequest, db: Session = Depends(get_db)):
    user_id = payload.user_id
    log_date = payload.log_date or date.today()

    # 1) Find active pregnancy
    pregnancy = (
        db.query(Pregnancy)
        .filter(Pregnancy.user_id == user_id, Pregnancy.is_active == True)
        .order_by(Pregnancy.id.desc())
        .first()
    )

    if not pregnancy:
        raise HTTPException(status_code=404, detail="No active pregnancy found for user")

    # 2) Create or get daily health_log (1 per day)
    existing_log = (
        db.query(HealthLog)
        .filter(HealthLog.user_id == user_id, HealthLog.log_date == log_date)
        .first()
    )

    if existing_log:
        health_log = existing_log
    else:
        health_log = HealthLog(
            user_id=user_id,
            pregnancy_id=pregnancy.id,
            log_date=log_date,
            overall_feeling=None,
            daily_notes=None
        )
        db.add(health_log)
        db.commit()
        db.refresh(health_log)

    # 3) Save water (simple approach: insert row)
    water = WaterLog(
        health_log_id=health_log.id,
        glasses=int(payload.water_glasses)
    )
    db.add(water)

    # 4) Save sleep
    sleep = SleepLog(
        health_log_id=health_log.id,
        hours=float(payload.sleep_hours)
    )
    db.add(sleep)

    # 5) Save symptoms (insert each selected symptom)
    # (simple: insert rows each time you save; later you can "clear today then insert")
    for s in payload.symptoms:
        sym = SymptomLog(
            health_log_id=health_log.id,
            symptom_name=s,
            severity=3
        )
        db.add(sym)

    db.commit()

    return {
        "message": "Tracker saved",
        "health_log_id": health_log.id,
        "pregnancy_id": pregnancy.id,
        "current_week": pregnancy.current_week,
        "due_date": str(pregnancy.due_date_calculated)
    }
