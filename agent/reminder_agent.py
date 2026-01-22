from datetime import datetime, timedelta
from db import get_db_connection

def generate_daily_reminders(user_id: int):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    now = datetime.now()

    # 1️⃣ Hydration reminder (every day)
    cursor.execute("""
        INSERT INTO notifications (user_id, notification_type, title, message, scheduled_time)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        user_id,
        "hydration",
        "Time to drink water 💧",
        "Drink at least one glass of water to stay hydrated.",
        now + timedelta(hours=1)
    ))

    # 2️⃣ Medication reminders
    cursor.execute("""
        SELECT * FROM medications 
        WHERE user_id=%s AND is_active=TRUE
    """, (user_id,))
    meds = cursor.fetchall()

    for med in meds:
        cursor.execute("""
            INSERT INTO notifications (user_id, notification_type, title, message, scheduled_time)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            user_id,
            "medication",
            f"Take {med['medication_name']} 💊",
            f"Dosage: {med['dosage_per_intake']}",
            now + timedelta(hours=2)
        ))

    # 3️⃣ Doctor appointment reminders
    cursor.execute("""
        SELECT * FROM appointments
        WHERE user_id=%s AND appointment_datetime > NOW()
    """, (user_id,))
    appointments = cursor.fetchall()

    for appt in appointments:
        reminder_time = appt["appointment_datetime"] - timedelta(hours=24)

        cursor.execute("""
            INSERT INTO notifications (user_id, notification_type, title, message, scheduled_time)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            user_id,
            "visit",
            "Doctor Appointment Tomorrow 🏥",
            appt["purpose"],
            reminder_time
        ))

    db.commit()
    cursor.close()
    db.close()
