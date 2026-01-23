from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import SessionLocal
from models.pregnancy import Pregnancy
from agent.rag import PregnancyRAG

router = APIRouter(prefix="/insights", tags=["AI"])
rag = PregnancyRAG()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/{user_id}")
def get_daily_insight(user_id: int, db: Session = Depends(get_db)):
    pregnancy = (
        db.query(Pregnancy)
        .filter(Pregnancy.user_id == user_id, Pregnancy.is_active == True)
        .first()
    )

    if not pregnancy:
        return {
            "week": 0,
            "summary": "No pregnancy data found",
            "risk": {},
            "trends": {},
            "recommendations": []
        }

    week = pregnancy.current_week or 1
    knowledge = rag.get_week_knowledge(week) or {}

    summary = knowledge.get("summary", "You are doing well. Keep following healthy habits.")
    recommendations = knowledge.get("recommendations", [
        "Drink enough water",
        "Get good sleep",
        "Eat balanced meals"
    ])

    return {
        "week": week,
        "summary": summary,
        "risk": {
            "dehydration": "Low",
            "fatigue": "Medium" if week > 28 else "Low"
        },
        "trends": {
            "hydration": "Stable",
            "sleep": "Stable",
            "baby_movement": "Normal"
        },
        "recommendations": recommendations
    }
