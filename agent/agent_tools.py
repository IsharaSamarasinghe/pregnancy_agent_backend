from agent.rag import get_rag
from datetime import datetime
from agent.rag import PregnancyRAG
from sqlalchemy import text

rag = PregnancyRAG()

def generate_daily_summary(db, user_id: int):
    # 1️⃣ Get latest pregnancy
    pregnancy = db.execute(text("""
        SELECT id, current_week
        FROM pregnancies
        WHERE user_id = :uid AND is_active = TRUE
        ORDER BY created_at DESC
        LIMIT 1
    """), {"uid": user_id}).fetchone()

    if not pregnancy:
        return "No active pregnancy found."

    pregnancy_id, week = pregnancy

    # 2️⃣ Get today's health log
    health = db.execute(text("""
        SELECT hl.id, wl.glasses, sl.hours
        FROM health_logs hl
        LEFT JOIN water_logs wl ON wl.health_log_id = hl.id
        LEFT JOIN sleep_logs sl ON sl.health_log_id = hl.id
        WHERE hl.user_id = :uid
        ORDER BY hl.log_date DESC
        LIMIT 1
    """), {"uid": user_id}).fetchone()

    if not health:
        return "No health data logged today."

    log_id, water, sleep = health

    # 3️⃣ Apply safety rules
    alerts = []
    if water is not None and water < 8:
        alerts.append("low water intake")
    if sleep is not None and sleep < 6:
        alerts.append("poor sleep")

    # 4️⃣ Retrieve pregnancy knowledge (RAG)
    knowledge = rag.get_week_knowledge(week)

    hydration_tip = knowledge.get("hydration", "")
    baby_info = knowledge.get("baby_development", "")

    # 5️⃣ Generate explanation (LLM placeholder)
    summary = f"""
Pregnancy Week {week}

Baby development:
{baby_info}

Today's health:
- Water intake: {water or 'not logged'}
- Sleep hours: {sleep or 'not logged'}

"""

    if alerts:
        summary += "⚠️ Observations:\n"
        for alert in alerts:
            summary += f"- {alert}\n"
        summary += f"\nAdvice: {hydration_tip}\n"
    else:
        summary += "✅ You are doing well today."

    # 6️⃣ Save insight
    db.execute(text("""
        INSERT INTO ai_insights (user_id, insight_type, message)
        VALUES (:uid, 'daily_summary', :msg)
    """), {"uid": user_id, "msg": summary})
    db.commit()

    return summary