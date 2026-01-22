from apscheduler.schedulers.background import BackgroundScheduler
from agent.agent_tools import generate_daily_summary

scheduler = BackgroundScheduler()

def autonomous_daily_check():
    sample_data = {
        "water": 5,
        "sleep": 6,
        "symptoms": ["fatigue"]
    }
    result = generate_daily_summary(sample_data)
    print("AUTONOMOUS AGENT RESULT:", result)

def start_scheduler():
    scheduler.add_job(
        func=lambda: generate_daily_reminders(user_id=1),
        trigger="cron",
        hour=7  # every day at 7 AM
    )

scheduler.add_job(autonomous_daily_check, "interval", hours=24)
scheduler.start()
