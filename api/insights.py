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
        .filter(
            Pregnancy.user_id == user_id,
            Pregnancy.is_active == True
        )
        .first()
    )

    if not pregnancy:
        return {"message": "No active pregnancy found"}

    week = pregnancy.current_week
    advice = rag.get_week_knowledge(week)

    return {
        "summary": advice.get(
            "summary",
            "You are doing well today. Continue healthy habits."
        ),
        "risk": {
            "dehydration": "Low",
            "fatigue": "Low"
        },
        "trends": {
            "hydration": "Stable",
            "sleep": "Stable",
            "baby_movement": "Stable"
        },
        "recommendations": advice.get(
            "recommendations",
            [
                "Drink enough water",
                "Get adequate rest",
                "Attend prenatal checkups"
            ]
        )
    }
