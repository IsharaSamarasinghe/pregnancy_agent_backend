from fastapi import APIRouter
from agent.rag import PregnancyRAG

router = APIRouter(prefix="/chat", tags=["Chat"])
rag = PregnancyRAG()

@router.post("")
def chat(data: dict):
    question = data.get("question", "").lower()
    week = int(data.get("week", 1))

    knowledge = rag.get_week_knowledge(week)
    answer = knowledge["summary"]

    if "food" in question:
        answer = "Eat fruits, vegetables, fish, eggs, and avoid junk food."
    elif "water" in question:
        answer = "Drink at least 2–3 liters water daily."
    elif "baby" in question:
        answer = "Your baby is growing normally this week."
    elif "pain" in question:
        answer = "Mild pain is normal. Severe pain needs doctor visit."
    elif "sleep" in question:
        answer = "Sleep on your side and use pillows for comfort."

    return {
        "answer": answer,
        "recommendations": knowledge["recommendations"]
    }
