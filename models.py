from sqlalchemy import Column, String, DateTime, ForeignKey,Boolean , Integer
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from sqlalchemy.sql.functions import now

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name = Column(String, nullable=False)

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String,
        nullable=False
    )


class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    image_url = Column(
        String,
        nullable=False
    )

    doctor_name = Column(
        String,
        nullable=True
    )

    prescription_date = Column(
        DateTime,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
            server_default=now()
    )


class Medication(Base):
    __tablename__ = "medications"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    prescription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("prescriptions.id"),
        nullable=False
    )

    name = Column(
        String,
        nullable=False
    )

    generic_name = Column(
        String,
        nullable=True
    )

    strength = Column(
        String,
        nullable=True
    )

    frequency = Column(
        String,
        nullable=True
    )

    duration = Column(
        String,
        nullable=True
    )

    instructions = Column(
        String,
        nullable=True
    )

    confidence = Column(
        String,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
            server_default=now()
    )


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    medication_id = Column(
        UUID(as_uuid=True),
        ForeignKey("medications.id"),
        nullable=False
    )

    scheduled_date = Column(
        DateTime,
        nullable=False
    )

    scheduled_time = Column(
        DateTime,
        nullable=False
    )

    status = Column(
        String,
        default="PENDING",
        nullable=False
    )

    taken_at = Column(
        DateTime,
        nullable=True
    )

    grace_period_minutes = Column(
    Integer,
    default=15,
    nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
            server_default=now()
    )


class AdherenceLog(Base):
    __tablename__ = "adherence_logs"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    schedule_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schedules.id"),
        nullable=False
    )

    status = Column(
        String,
        nullable=False
    )

    recorded_at = Column(
        DateTime(timezone=True),
            server_default=now()
    )

    notes = Column(
        String,
        nullable=True
    )


class MedicineScan(Base):
    __tablename__ = "medicine_scans"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    medication_id = Column(
        UUID(as_uuid=True),
        ForeignKey("medications.id"),
        nullable=False
    )

    image_url = Column(
        String,
        nullable=False
    )

    detected_name = Column(
        String,
        nullable=True
    )

    detected_strength = Column(
        String,
        nullable=True
    )

    expiry_date = Column(
        String,
        nullable=True
    )

    match_status = Column(
        String,
        nullable=True
    )

    confidence = Column(
        String,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
            server_default=now()
    )   

class PrescriptionVersion(Base):
    __tablename__ = "prescription_versions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    prescription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("prescriptions.id"),
        nullable=False
    )

    version = Column(
        String,
        nullable=False
    )

    image_url = Column(
        String,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
            server_default=now()
    )             


class Caregiver(Base):
    __tablename__ = "caregivers"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    patient_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    caregiver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    can_view_medications = Column(
        String,
        default="false"
    )

    can_view_adherence = Column(
        String,
        default="true"
    )

    can_view_prescriptions = Column(
        String,
        default="false"
    )
    ########## update class feature ######
    receive_missed_dose_alerts = Column(
    Boolean,
    default=True,
    nullable=False
    )
    ########################################

    created_at = Column(
       DateTime(timezone=True),
    server_default=now() 
    )


class DeviceToken(Base):
    __tablename__ = "device_tokens"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    token = Column(
        String,
        unique=True,
        nullable=False
    )

    platform = Column(
        String,
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )

    schedule_id = Column(
        UUID(as_uuid=True),
        ForeignKey("schedules.id"),
        nullable=True
    )

    notification_type = Column(
        String,
        nullable=False
    )

    title = Column(
        String,
        nullable=False
    )

    message = Column(
        String,
        nullable=False
    )

    scheduled_at = Column(
        DateTime,
        nullable=False
    )

    sent_at = Column(
        DateTime,
        nullable=True
    )

    status = Column(
        String,
        default="PENDING",
        nullable=False
    )

    delivery_channel = Column(
        String,
        default="PUSH",
        nullable=False
    )

    priority = Column(
        String,
        default="NORMAL",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
    server_default=now()
    )