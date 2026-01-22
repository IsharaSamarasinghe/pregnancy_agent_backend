from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from database.db import SessionLocal

router = APIRouter(prefix="/reminders", tags=["Reminders"])


@router.get("/{user_id}")
def get_reminders(user_id: int):
    db = SessionLocal()

    try:
        result = db.execute(
            text("""
                SELECT 
                    id,
                    notification_type AS type,
                    title,
                    message,
                    scheduled_time,
                    is_read
                FROM notifications
                WHERE user_id = :user_id
                  AND is_read = 0
                ORDER BY scheduled_time
            """),
            {"user_id": user_id}
        )

        reminders = [
            {
                "id": row.id,
                "type": row.type,
                "title": row.title,
                "message": row.message,
                "scheduled_time": row.scheduled_time,
                "is_completed": row.is_read
            }
            for row in result
        ]

        return reminders

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()
