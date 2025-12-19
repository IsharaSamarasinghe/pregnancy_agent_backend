from agent.rag import get_rag
from datetime import datetime

def daily_summary(data):
    rag = get_rag()

    water = data.get("water", 0)
    sleep = data.get("sleep", 0)
    symptoms = data.get("symptoms", [])

    advice = []

    if water < 8:
        advice.append("Increase your water intake today.")

    if sleep < 7:
        advice.append("Try to get more rest.")

    if "pain" in symptoms:
        advice.append("If pain continues, consider contacting your doctor.")

    rag_advice = rag.query("Give pregnancy care advice")

    return {
        "date": str(datetime.now()),
        "agent_analysis": advice,
        "rag_guidance": rag_advice
    }
