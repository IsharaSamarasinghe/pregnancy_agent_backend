from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from database.db import SessionLocal
from models.pregnancy import Pregnancy
from models.health_log import HealthLog
from models.water_log import WaterLog
from models.sleep_log import SleepLog
from models.symptom_log import SymptomLog
from agent.rag import PregnancyRAG

router = APIRouter(prefix="/chat", tags=["Chat"])
rag = PregnancyRAG()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _today_context(user_id: int, db: Session):
    """Fetch today's tracker info from DB. Returns a dict with water, sleep, symptoms."""
    # active pregnancy
    pregnancy = db.query(Pregnancy).filter(
        Pregnancy.user_id == user_id,
        Pregnancy.is_active == True
    ).first()

    if not pregnancy:
        return None, {"error": "No active pregnancy found"}

    # today's health_log
    hl = db.query(HealthLog).filter(
        HealthLog.user_id == user_id,
        HealthLog.pregnancy_id == pregnancy.id,
        HealthLog.log_date == date.today()
    ).first()

    if not hl:
        return pregnancy, {
            "has_today_log": False,
            "water_glasses": None,
            "sleep_hours": None,
            "symptoms": [],
        }

    # water: sum glasses for the day (can have multiple rows)
    water_sum = db.query(WaterLog).filter(WaterLog.health_log_id == hl.id).all()
    water_glasses = sum([w.glasses or 0 for w in water_sum]) if water_sum else 0

    # sleep: take latest row
    sleep = db.query(SleepLog).filter(SleepLog.health_log_id == hl.id).order_by(SleepLog.id.desc()).first()
    sleep_hours = float(sleep.hours) if sleep and sleep.hours is not None else None

    # symptoms: list symptom names + severity
    symptoms_rows = db.query(SymptomLog).filter(SymptomLog.health_log_id == hl.id).all()
    symptoms = [{"name": s.symptom_name, "severity": s.severity} for s in symptoms_rows] if symptoms_rows else []

    return pregnancy, {
        "has_today_log": True,
        "water_glasses": water_glasses,
        "sleep_hours": sleep_hours,
        "symptoms": symptoms,
        "overall_feeling": hl.overall_feeling,
        "daily_notes": hl.daily_notes
    }


@router.post("")
def chat(payload: dict, db: Session = Depends(get_db)):
    """
    payload:
      {
        "user_id": 2,
        "question": "hi",
        "week": 16   (optional, can be ignored because pregnancy.current_week is in DB)
      }
    """
    user_id = int(payload.get("user_id", 0))
    question_raw = (payload.get("question") or "").strip()
    if not question_raw:
        return {"answer": "Hi ❤️ What would you like to know today?"}

    # ✅ pull context from DB
    pregnancy, ctx = _today_context(user_id, db)
    if pregnancy is None:
        return {"answer": "I couldn’t find an active pregnancy profile for you yet. Please complete signup/pregnancy details first."}

    week = pregnancy.current_week or 1
    knowledge = rag.get_week_knowledge(week) or {}
    week_summary = knowledge.get("summary", "You’re doing great. Small healthy steps today really matter.")
    week_recs = knowledge.get("recommendations", ["Drink water", "Rest well", "Eat balanced meals"])

    q = question_raw.lower()

    # ✅ friendly greeting
    if q in ["hi", "hello", "hey", "good morning", "good evening"]:
        # incorporate DB info if exists
        if ctx.get("has_today_log"):
            water = ctx.get("water_glasses")
            sleep = ctx.get("sleep_hours")
            symptoms = ctx.get("symptoms", [])

            sym_text = "none" if not symptoms else ", ".join([f"{s['name']} (sev {s['severity']})" for s in symptoms])
            return {
                "answer": (
                    f"Hi 💗 How are you feeling today?\n\n"
                    f"Here’s what I see from today’s tracker:\n"
                    f"• Water: {water} glasses\n"
                    f"• Sleep: {sleep if sleep is not None else 'not logged'} hours\n"
                    f"• Symptoms: {sym_text}\n\n"
                    f"For week {week}: {week_summary}"
                ),
                "recommendations": week_recs
            }
        else:
            return {
                "answer": (
                    f"Hi 💗 How are you feeling today?\n\n"
                    f"I don’t see today’s tracker entry yet. If you log water/sleep/symptoms in Tracker, I can give advice based on your real data.\n\n"
                    f"For week {week}: {week_summary}"
                ),
                "recommendations": week_recs
            }

    # ✅ water-specific advice using DB
    if "water" in q or "hydration" in q or "drink" in q:
        water = ctx.get("water_glasses")
        if water is None:
            return {"answer": "I can help with hydration tips 💧. Please log your water intake in Tracker so I can personalize it."}
        if water < 6:
            return {"answer": f"You’ve logged {water} glasses today 💧. Try to sip regularly and aim for ~8–10 glasses unless your doctor advised otherwise."}
        return {"answer": f"Nice work 💧 You’ve logged {water} glasses today. Keep it steady through the evening."}

    # ✅ sleep-specific advice using DB
    if "sleep" in q or "tired" in q or "fatigue" in q:
        sleep = ctx.get("sleep_hours")
        if sleep is None:
            return {"answer": "I can guide your sleep routine 😴. Please log sleep in Tracker so I can tailor the advice to your pattern."}
        if sleep < 7:
            return {"answer": f"You logged {sleep} hours 😴. Try a short nap, reduce caffeine late day, and use pillows to support side-sleeping."}
        return {"answer": f"Good rest 😴 You logged {sleep} hours. Keep a consistent bedtime if possible."}

    # ✅ symptom-aware advice using DB
    if "symptom" in q or "pain" in q or "cramp" in q or "nausea" in q or "headache" in q:
        symptoms = ctx.get("symptoms", [])
        if not ctx.get("has_today_log"):
            return {"answer": "Tell me what symptom you’re feeling (or log it in Tracker), and I’ll guide you gently 💗."}

        # mention what we see
        if symptoms:
            sym_list = ", ".join([s["name"] for s in symptoms])
            return {
                "answer": (
                    f"I see you logged these symptoms today: {sym_list}.\n\n"
                    f"If anything is severe, sudden, bleeding, fever, or you feel unsafe—please contact a healthcare professional immediately.\n\n"
                    f"For your current week {week}: {week_summary}"
                ),
                "recommendations": week_recs
            }

        return {"answer": "I don’t see symptoms logged today. If you’re feeling anything, tell me the symptom name and severity (1–5) 💗."}

    # ✅ “week x focus” question (uses knowledge)
    if "week" in q and ("focus" in q or "should i" in q or "what to do" in q):
        return {
            "answer": f"For week {week}, here’s a gentle focus:\n\n{week_summary}\n\nTop tips:\n• " + "\n• ".join(week_recs[:5]),
            "recommendations": week_recs
        }

    # ✅ fallback: week knowledge + warm tone
    return {
        "answer": (
            f"Thanks for sharing 💗\n\n"
            f"Based on week {week}: {week_summary}\n\n"
            f"If you want, ask about water, sleep, symptoms, or baby growth — I can use your tracker data too."
        ),
        "recommendations": week_recs
    }
