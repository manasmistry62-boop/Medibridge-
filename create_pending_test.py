from datetime import datetime

from database import SessionLocal
from models import Schedule


db = SessionLocal()

try:
    schedule = Schedule(
        medication_id="de588d40-f330-4603-b8c4-3eccd254020c",
        scheduled_date=datetime.now(),
        scheduled_time=datetime.now(),
        status="PENDING",
        grace_period_minutes=10
    )

    db.add(schedule)
    db.commit()
    db.refresh(schedule)

    print("================================")
    print("✅ PENDING TEST SCHEDULE CREATED")
    print("Schedule ID:", schedule.id)
    print("Status:", schedule.status)
    print("================================")

except Exception as e:
    db.rollback()
    print("❌ ERROR:", e)

finally:
    db.close()