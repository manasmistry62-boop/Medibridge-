from datetime import datetime, timedelta

from database import SessionLocal
from models import (
    User,
    Prescription,
    Medication,
    Schedule,
    Caregiver
)


db = SessionLocal()

try:
    # Patient
    patient = User(
        name="Test Patient",
        email="patient@test.com",
        password_hash="test"
    )

    # Caregiver
    caregiver_user = User(
        name="Test Caregiver",
        email="caregiver@test.com",
        password_hash="test"
    )

    db.add(patient)
    db.add(caregiver_user)

    db.flush()

    # Prescription
    prescription = Prescription(
        user_id=patient.id,
        image_url="test-prescription.jpg",
        doctor_name="Dr. Test",
        prescription_date=datetime.now()
    )

    db.add(prescription)
    db.flush()

    # Medication
    medication = Medication(
        prescription_id=prescription.id,
        name="Test Medicine",
        generic_name="Test Generic",
        strength="500 mg",
        frequency="1 time/day",
        duration="5 days",
        instructions="After food",
        confidence="1.0"
    )

    db.add(medication)
    db.flush()

    # Already expired schedule
    schedule = Schedule(
        medication_id=medication.id,
        scheduled_date=datetime.now(),
        scheduled_time=datetime.now() - timedelta(minutes=20),
        status="PENDING",
        grace_period_minutes=10
    )

    db.add(schedule)

    # Caregiver relationship
    caregiver = Caregiver(
        patient_id=patient.id,
        caregiver_id=caregiver_user.id,
        receive_missed_dose_alerts=True
    )

    db.add(caregiver)

    db.commit()

    print("\n===================================")
    print("✅ TEST DATA CREATED")
    print("===================================")
    print(f"Patient ID    : {patient.id}")
    print(f"Caregiver ID  : {caregiver_user.id}")
    print(f"Medication ID : {medication.id}")
    print(f"Schedule ID   : {schedule.id}")
    print("===================================\n")

except Exception as e:
    db.rollback()
    print("❌ ERROR:", e)

finally:
    db.close()