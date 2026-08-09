from celery import Celery


celery_app = Celery(
    "medibridge",

    broker="redis://localhost:6379/0",

    backend="redis://localhost:6379/1",

    include=[
        "tasks"
    ]
)


# ============================================================
# TIMEZONE
# ============================================================

celery_app.conf.timezone = "Asia/Kolkata"

celery_app.conf.enable_utc = False


# ============================================================
# CELERY BEAT
# ============================================================

celery_app.conf.beat_schedule = {

    # --------------------------------------------------------
    # Medication reminder
    # --------------------------------------------------------

    "send-medication-reminders-every-minute": {

        "task":
            "tasks.send_medication_reminders",

        "schedule":
            60.0,
    },


    # --------------------------------------------------------
    # Missed dose detection
    # --------------------------------------------------------

    "check-medication-schedules-every-minute": {

        "task":
            "tasks.check_medication_schedules",

        "schedule":
            60.0,
    },

}