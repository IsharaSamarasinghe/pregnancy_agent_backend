from fastapi import FastAPI
from agent.agent_tools import daily_summary
from agent import scheduler

app = FastAPI(title="Pregnancy AI Agent")

@app.get("/")
def health():
    return {"status": "AI Agent running"}

@app.post("/daily-summary")
def daily_summary_endpoint(data: dict):
    return {
        "summary": daily_summary(data)
    }
