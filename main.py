from fastapi import FastAPI
from database import engine, Base
import models

from fastapi import HTTPException
from datetime import datetime,timedelta 
from pydantic import BaseModel

from database import SessionLocal
from models import User, Prescription, Medication, Schedule
from fastapi.middleware.cors import CORSMiddleware

import os
import uuid

from fastapi import UploadFile, File
from fastapi import HTTPException

from ocr_service import extract_text_from_image
from prescription_parser import parse_prescription_text

import json

from pydantic import BaseModel

from models import DeviceToken

app = FastAPI(title="MediBridge API")


class DeviceRegistration(BaseModel):

    user_id: str
    subscription: dict
    platform: str = "WEB"

@app.get("/notifications/vapid-public-key")
def get_vapid_public_key():

    return {
        "public_key":
            os.getenv("VAPID_PUBLIC_KEY")
    }    


@app.post("/notifications/register-device")
def register_device(
    data: DeviceRegistration
):

    db = SessionLocal()

    try:

        subscription_json = json.dumps(
            data.subscription
        )

        existing = (
            db.query(DeviceToken)
            .filter(
                DeviceToken.token
                == subscription_json
            )
            .first()
        )


        if existing:

            existing.user_id = data.user_id
            existing.platform = data.platform
            existing.is_active = True

        else:

            device = DeviceToken(

                user_id=data.user_id,

                token=subscription_json,

                platform=data.platform,

                is_active=True
            )

            db.add(device)


        db.commit()


        return {
            "success": True,
            "message":
                "Device registered successfully."
        }


    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


    finally:

        db.close()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads/prescriptions"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "MediBridge Backend is running 🚀"
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect():
            return {
                "status": "healthy",
                "database": "connected"
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }


@app.post("/schedules/{schedule_id}/taken")
def mark_schedule_as_taken(schedule_id: str):

    db = SessionLocal()

    try:

        schedule = (
            db.query(Schedule)
            .filter(
                Schedule.id == schedule_id
            )
            .first()
        )

        if not schedule:

            raise HTTPException(
                status_code=404,
                detail="Schedule not found"
            )

        # Already completed
        if schedule.status == "TAKEN":

            return {
                "message": "Dose already marked as taken",
                "status": "TAKEN"
            }

        # Cannot take a dose which is already missed
        if schedule.status == "MISSED":

            raise HTTPException(
                status_code=400,
                detail="This dose has already been marked as missed"
            )

        schedule.status = "TAKEN"

        db.commit()

        return {
            "message": "Medication marked as taken",
            "schedule_id": str(schedule.id),
            "status": "TAKEN"
        }

    except HTTPException:
        raise

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        db.close()


@app.get("/schedules/upcoming")
def get_upcoming_schedules():

    db = SessionLocal()

    try:
        schedules = (
            db.query(Schedule)
            .filter(
                Schedule.status == "PENDING"
            )
            .order_by(
                Schedule.scheduled_time.asc()
            )
            .all()
        )

        result = []

        for schedule in schedules:

            medication = (
                db.query(Medication)
                .filter(
                    Medication.id == schedule.medication_id
                )
                .first()
            )

            if not medication:
                continue

            result.append({
                "schedule_id": str(schedule.id),
                "medication_name": medication.name,
                "strength": medication.strength,
                "scheduled_time": schedule.scheduled_time,
                "status": schedule.status,
                "instructions": medication.instructions
            })

        return {
            "count": len(result),
            "schedules": result
        }

    finally:
        db.close()            


@app.post("/prescriptions/scan")
async def scan_prescription(
    file: UploadFile = File(...)
):

    # -------------------------------------------------
    # Validate file type
    # -------------------------------------------------

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/jpg",
        "image/webp"
    }

    if file.content_type not in allowed_types:

        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed."
        )


    # -------------------------------------------------
    # Generate unique filename
    # -------------------------------------------------

    extension = os.path.splitext(
        file.filename or ""
    )[1].lower()

    if not extension:
        extension = ".jpg"


    filename = (
        f"{uuid.uuid4()}"
        f"{extension}"
    )


    file_path = os.path.join(
        UPLOAD_DIR,
        filename
    )


    # -------------------------------------------------
    # Save uploaded image
    # -------------------------------------------------

    contents = await file.read()

    with open(
        file_path,
        "wb"
    ) as buffer:

        buffer.write(contents)


    # -------------------------------------------------
    # OCR
    # -------------------------------------------------

    try:

        extracted_lines = (
            extract_text_from_image(
                file_path
            )
        )

    except Exception as e:

        # Remove failed upload
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=f"OCR failed: {str(e)}"
        )


    # -------------------------------------------------
    # Prepare clean text
    # -------------------------------------------------

    text_lines = [
        item["text"]
        for item in extracted_lines
        if item.get("text")
    ]


    full_text = "\n".join(
        text_lines
    )
    structured_data = parse_prescription_text(
    full_text
    )


    # -------------------------------------------------
    # Return OCR result
    # -------------------------------------------------

    return {
    "success": True,

    "filename": filename,

    "text": full_text,

    "lines": extracted_lines,

    "medicines": structured_data["medicines"],

    "medicine_count": len(
        structured_data["medicines"]
    ),

    "requires_review": (
        len(structured_data["medicines"]) == 0
        or any(
            medicine["needs_review"]
            for medicine in structured_data["medicines"]
        )
    ),

    "message": (
        "Prescription scanned successfully. "
        "Please review and confirm all extracted medicines "
        "before creating the medication schedule."
    )
}

# ============================================================
# CONFIRM PRESCRIPTION
# ============================================================

class ConfirmMedicine(BaseModel):
    medicine_name: str
    strength: str | None = None
    dosage: str | None = None
    frequency: str | None = None
    instructions: str | None = None
    confidence: float | None = None


class ConfirmPrescriptionRequest(BaseModel):
    user_id: str
    filename: str
    medicines: list[ConfirmMedicine]


def get_frequency_hours(frequency: str | None):
    """
    Convert common prescription frequencies into hours.
    """

    if not frequency:
        return None

    frequency = frequency.upper().strip()

    mapping = {
        "Q24H": 24,
        "QD": 24,
        "OD": 24,

        "Q12H": 12,
        "BID": 12,
        "BD": 12,

        "Q8H": 8,
        "TID": 8,
        "TDS": 8,

        "Q6H": 6,

        "Q4H": 4,

        "QID": 6,
        "QDS": 6,
    }

    return mapping.get(frequency)


@app.post("/prescriptions/confirm")
def confirm_prescription(
    data: ConfirmPrescriptionRequest
):

    db = SessionLocal()

    try:

        # ----------------------------------------------------
        # Validate user
        # ----------------------------------------------------

        user = (
            db.query(User)
            .filter(
                User.id == data.user_id
            )
            .first()
        )

        if not user:

            raise HTTPException(
                status_code=404,
                detail="User not found."
            )


        # ----------------------------------------------------
        # Validate medicines
        # ----------------------------------------------------

        if not data.medicines:

            raise HTTPException(
                status_code=400,
                detail="No medicines provided."
            )


        # ----------------------------------------------------
        # Create Prescription
        # ----------------------------------------------------

        prescription = Prescription(

            user_id=user.id,

            image_url=(
                f"/uploads/prescriptions/"
                f"{data.filename}"
            ),

            doctor_name=None,

            prescription_date=datetime.now()
        )

        db.add(prescription)

        db.flush()


        # ----------------------------------------------------
        # Create medications + schedules
        # ----------------------------------------------------

        created_medicines = []

        created_schedules = []


        for medicine_data in data.medicines:

            medication = Medication(

                prescription_id=prescription.id,

                name=medicine_data.medicine_name,

                generic_name=None,

                strength=medicine_data.strength,

                frequency=medicine_data.frequency,

                duration=None,

                instructions=medicine_data.instructions,

                confidence=(
                    str(medicine_data.confidence)
                    if medicine_data.confidence is not None
                    else None
                )
            )

            db.add(medication)

            db.flush()


            created_medicines.append({
                "id": str(medication.id),
                "name": medication.name,
                "strength": medication.strength,
                "dosage": medicine_data.dosage,
                "frequency": medication.frequency
            })


            # ------------------------------------------------
            # Create first schedule
            # ------------------------------------------------

            hours = get_frequency_hours(
                medicine_data.frequency
            )


            if hours:

                now_time = datetime.now()

                schedule = Schedule(

                    medication_id=medication.id,

                    scheduled_date=now_time,

                    scheduled_time=now_time,

                    status="PENDING",

                    grace_period_minutes=15
                )

                db.add(schedule)

                db.flush()


                created_schedules.append({
                    "id": str(schedule.id),
                    "medication_id": str(medication.id),
                    "scheduled_time": str(
                        schedule.scheduled_time
                    ),
                    "status": schedule.status
                })


        # ----------------------------------------------------
        # Save everything
        # ----------------------------------------------------

        db.commit()


        return {

            "success": True,

            "prescription_id":
                str(prescription.id),

            "medicines":
                created_medicines,

            "schedules":
                created_schedules,

            "message":
                "Prescription confirmed successfully."
        }


    except HTTPException:

        db.rollback()

        raise


    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


    finally:

        db.close()