from datetime import datetime, timedelta

from celery_app import celery_app
from database import SessionLocal

from models import (
    Schedule,
    Medication,
    Prescription,
    Caregiver,
    Notification
)

from notification_service import send_notification


# ============================================================
# TEST TASK
# ============================================================

@celery_app.task
def test_task():

    print("MediBridge Celery task executed!")

    return "SUCCESS"


# ============================================================
# MEDICATION REMINDER
# ============================================================

@celery_app.task
def send_medication_reminders():

    db = SessionLocal()

    try:

        now = datetime.now()

        schedules = (
            db.query(Schedule)
            .filter(
                Schedule.status == "PENDING",
                Schedule.scheduled_time <= now
            )
            .all()
        )

        print(
            f"\nChecking reminders at {now}"
        )

        for schedule in schedules:

            # ------------------------------------------------
            # Prevent duplicate reminder
            # ------------------------------------------------

            existing_reminder = (
                db.query(Notification)
                .filter(
                    Notification.schedule_id == schedule.id,
                    Notification.notification_type
                    == "MEDICATION_REMINDER"
                )
                .first()
            )

            if existing_reminder:
                continue


            # ------------------------------------------------
            # Find medication + prescription
            # ------------------------------------------------

            result = (
                db.query(
                    Medication,
                    Prescription
                )
                .join(
                    Prescription,
                    Medication.prescription_id
                    == Prescription.id
                )
                .filter(
                    Medication.id
                    == schedule.medication_id
                )
                .first()
            )


            if not result:
                continue


            medication, prescription = result


            patient_id = prescription.user_id


            # ------------------------------------------------
            # Reminder message
            # ------------------------------------------------

            message = (
                f"It's time to take your "
                f"{medication.name}."
            )


            # ------------------------------------------------
            # Send notification
            # ------------------------------------------------

            send_notification(
                patient_id,
                "💊 Medication Reminder",
                message
            )


            # ------------------------------------------------
            # Save notification
            # ------------------------------------------------

            notification = Notification(

                user_id=patient_id,

                schedule_id=schedule.id,

                notification_type=
                    "MEDICATION_REMINDER",

                title=
                    "Medication Reminder",

                message=message,

                scheduled_at=
                    schedule.scheduled_time,

                sent_at=now,

                status="SENT",

                delivery_channel="CONSOLE",

                priority="NORMAL"
            )


            db.add(notification)


            print(
                f"💊 Reminder sent for "
                f"{medication.name}"
            )


        db.commit()


    except Exception as e:

        db.rollback()

        print(
            f"Error sending medication reminders: {e}"
        )


    finally:

        db.close()


# ============================================================
# MISSED DOSE CHECK
# ============================================================

@celery_app.task
def check_medication_schedules():

    db = SessionLocal()

    try:

        now = datetime.now()


        schedules = (
            db.query(Schedule)
            .filter(
                Schedule.status == "PENDING"
            )
            .all()
        )


        print(
            f"\nChecking missed doses at {now}"
        )


        for schedule in schedules:

            # ------------------------------------------------
            # Grace period
            # ------------------------------------------------

            deadline = (
                schedule.scheduled_time
                +
                timedelta(
                    minutes=
                    schedule.grace_period_minutes
                )
            )


            # Not missed yet

            if now < deadline:
                continue


            # ------------------------------------------------
            # Find medication + prescription
            # ------------------------------------------------

            result = (
                db.query(
                    Medication,
                    Prescription
                )
                .join(
                    Prescription,
                    Medication.prescription_id
                    == Prescription.id
                )
                .filter(
                    Medication.id
                    == schedule.medication_id
                )
                .first()
            )


            if not result:
                continue


            medication, prescription = result


            patient_id = prescription.user_id


            # ------------------------------------------------
            # Mark MISSED
            # ------------------------------------------------

            schedule.status = "MISSED"


            # =================================================
            # PATIENT ALERT
            # =================================================

            existing_patient_alert = (
                db.query(Notification)
                .filter(
                    Notification.schedule_id
                    == schedule.id,

                    Notification.user_id
                    == patient_id,

                    Notification.notification_type
                    == "MISSED_DOSE"
                )
                .first()
            )


            if not existing_patient_alert:

                user_message = (
                    f"Your scheduled dose of "
                    f"{medication.name} "
                    f"was not confirmed."
                )


                send_notification(

                    patient_id,

                    "🔴 Missed Dose Alert",

                    user_message
                )


                user_notification = Notification(

                    user_id=patient_id,

                    schedule_id=schedule.id,

                    notification_type=
                        "MISSED_DOSE",

                    title=
                        "Missed Dose Alert",

                    message=user_message,

                    scheduled_at=
                        schedule.scheduled_time,

                    sent_at=now,

                    status="SENT",

                    delivery_channel="CONSOLE",

                    priority="HIGH"
                )


                db.add(
                    user_notification
                )


            # =================================================
            # CAREGIVER ALERT
            # =================================================

            caregivers = (
                db.query(Caregiver)
                .filter(
                    Caregiver.patient_id
                    == patient_id,

                    Caregiver.receive_missed_dose_alerts
                    == True
                )
                .all()
            )


            for caregiver in caregivers:

                caregiver_id = caregiver.caregiver_id


                # ------------------------------------------------
                # Prevent duplicate caregiver alert
                # ------------------------------------------------

                existing_caregiver_alert = (
                    db.query(Notification)
                    .filter(
                        Notification.schedule_id
                        == schedule.id,

                        Notification.user_id
                        == caregiver_id,

                        Notification.notification_type
                        == "CAREGIVER_ALERT"
                    )
                    .first()
                )


                if existing_caregiver_alert:
                    continue


                caregiver_message = (
                    f"A scheduled dose of "
                    f"{medication.name} "
                    f"was not confirmed."
                )


                send_notification(

                    caregiver_id,

                    "🚨 Medication Alert",

                    caregiver_message
                )


                caregiver_notification = Notification(

                    user_id=caregiver_id,

                    schedule_id=schedule.id,

                    notification_type=
                        "CAREGIVER_ALERT",

                    title=
                        "Medication Alert",

                    message=caregiver_message,

                    scheduled_at=
                        schedule.scheduled_time,

                    sent_at=now,

                    status="SENT",

                    delivery_channel="CONSOLE",

                    priority="HIGH"
                )


                db.add(
                    caregiver_notification
                )


                print(
                    f"🚨 Caregiver {caregiver_id} "
                    f"alerted for "
                    f"{medication.name}"
                )


            print(
                f"❌ Dose {schedule.id} "
                f"marked MISSED"
            )


        db.commit()


    except Exception as e:

        db.rollback()

        print(
            f"Error checking medication schedules: {e}"
        )


    finally:

        db.close()


# ============================================================
# COMBINED MEDICATION MONITOR
# ============================================================

@celery_app.task
def medication_monitor():

    """
    Runs both:

    1. Medication reminders
    2. Missed-dose detection
    """

    print(
        "\n=============================="
    )

    print(
        "MediBridge Medication Monitor"
    )

    print(
        "=============================="
    )


    send_medication_reminders.delay()

    check_medication_schedules.delay()


    return "Medication monitor executed"