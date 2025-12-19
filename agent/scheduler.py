from apscheduler.schedulers.background import BackgroundScheduler
from agent.agent_tools import daily_summary

scheduler = BackgroundScheduler()

def autonomous_daily_check():
    sample_data = {
        "water": 5,
        "sleep": 6,
        "symptoms": ["fatigue"]
    }
    result = daily_summary(sample_data)
    print("AUTONOMOUS AGENT RESULT:", result)

scheduler.add_job(autonomous_daily_check, "interval", hours=24)
scheduler.start()
