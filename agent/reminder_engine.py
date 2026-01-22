from datetime import datetime, timedelta

def generate_reminders(user_data):
    reminders = []

    # Hydration reminder
    reminders.append({
        "type": "hydration",
        "title": "Drink Water 💧",
        "description": "Drink at least 1 glass of water",
        "scheduled_time": datetime.now() + timedelta(hours=1)
    })

    # Medication reminder
    if user_data.get("has_medication"):
        reminders.append({
            "type": "medication",
            "title": "Take Medication 💊",
            "description": "Take your prescribed supplement",
            "scheduled_time": datetime.now() + timedelta(hours=2)
        })

    return reminders
