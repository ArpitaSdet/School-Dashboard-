from datetime import datetime, timezone
from sqlalchemy import Boolean, Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    school_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    partner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    student_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[str] = mapped_column(String(64), default=utc_now_iso, nullable=False)


class PartnerModel(Base):
    __tablename__ = "partners"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_person: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(64), nullable=False)
    region: Mapped[str] = mapped_column(String(255), nullable=False)
    schools_assigned: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    active_cohorts: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    compliance_rate: Mapped[float] = mapped_column(Float, default=95.0, nullable=False)


class SchoolModel(Base):
    __tablename__ = "schools"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    partner_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    principal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    principal_email: Mapped[str] = mapped_column(String(255), nullable=False)
    principal_phone: Mapped[str] = mapped_column(String(64), nullable=False)
    faculty_name: Mapped[str] = mapped_column(String(255), nullable=False)
    faculty_phone: Mapped[str] = mapped_column(String(64), nullable=False)
    city: Mapped[str] = mapped_column(String(128), nullable=False)
    state: Mapped[str] = mapped_column(String(128), nullable=False)
    pin_code: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False)
    eligibility: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    coordinates: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    current_day: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    total_students_selected: Mapped[int] = mapped_column(Integer, default=18, nullable=False)
    health_status: Mapped[str] = mapped_column(String(32), default="healthy", nullable=False)
    banner_image: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(String(64), nullable=False)


class StudentModel(Base):
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    school_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    roll_no: Mapped[str] = mapped_column(String(64), nullable=False)
    gender: Mapped[str] = mapped_column(String(32), nullable=False)
    class_grade: Mapped[str] = mapped_column(String(16), nullable=False)
    group_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    avatar: Mapped[str] = mapped_column(Text, nullable=False)
    selection_stage: Mapped[str] = mapped_column(String(64), nullable=False)
    quiz_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    assignment_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attendance_rate: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    total_present_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_logged_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    modules_completed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    practicals_done: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    outreach_farmers_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    soil_samples_tested_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    capstone_submitted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    certificate_status: Mapped[str] = mapped_column(String(64), default="Incomplete_Data", nullable=False)
    missing_fields: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    badge_ids: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    certificate_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    verified_qr_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    parent_consent_signed: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    parent_consent_date: Mapped[str | None] = mapped_column(String(64), nullable=True)


class DailyLogModel(Base):
    __tablename__ = "daily_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    school_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    date: Mapped[str] = mapped_column(String(32), nullable=False)
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    faculty_id: Mapped[str] = mapped_column(String(64), nullable=False)
    faculty_name: Mapped[str] = mapped_column(String(255), nullable=False)
    module_number: Mapped[int] = mapped_column(Integer, nullable=False)
    module_title: Mapped[str] = mapped_column(String(255), nullable=False)
    topics_covered: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    learning_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    session_type: Mapped[str] = mapped_column(String(32), nullable=False)
    hours_taught: Mapped[float] = mapped_column(Float, nullable=False)
    planned_hours: Mapped[float] = mapped_column(Float, nullable=False)
    is_delayed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    delay_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    student_attendance: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    samples_tested_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    farmers_reached_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    campaigns_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    stock_used: Mapped[str] = mapped_column(Text, default="", nullable=False)
    incident_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    photos: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    principal_remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    partner_remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    submitted_at: Mapped[str | None] = mapped_column(String(64), nullable=True)


class SoilSampleModel(Base):
    __tablename__ = "soil_samples"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    sample_code: Mapped[str] = mapped_column(String(64), nullable=False)
    school_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    student_id: Mapped[str] = mapped_column(String(64), nullable=False)
    student_name: Mapped[str] = mapped_column(String(255), nullable=False)
    group_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    date: Mapped[str] = mapped_column(String(32), nullable=False)
    village: Mapped[str] = mapped_column(String(255), nullable=False)
    farmer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    farmer_phone: Mapped[str] = mapped_column(String(64), nullable=False)
    crop_type: Mapped[str] = mapped_column(String(128), nullable=False)
    parameters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    health_score: Mapped[int] = mapped_column(Integer, default=75, nullable=False)
    health_category: Mapped[str] = mapped_column(String(32), nullable=False)
    report_status: Mapped[str] = mapped_column(String(32), nullable=False)
    soilenz_device_id: Mapped[str] = mapped_column(String(64), nullable=False)


class FarmerOutreachModel(Base):
    __tablename__ = "farmer_outreach"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    school_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    date: Mapped[str] = mapped_column(String(32), nullable=False)
    group_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    student_names: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    village: Mapped[str] = mapped_column(String(255), nullable=False)
    farmer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(64), nullable=False)
    land_area_hectares: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    primary_crop: Mapped[str] = mapped_column(String(128), nullable=False)
    soil_sample_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    advice_given: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)


class CampaignModel(Base):
    __tablename__ = "campaigns"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    school_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    date: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    village: Mapped[str] = mapped_column(String(255), nullable=False)
    attendees_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    topics_covered: Mapped[str] = mapped_column(Text, nullable=False)
    group_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    photos: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


class BudgetLineModel(Base):
    __tablename__ = "budget_lines"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    planned_amount: Mapped[float] = mapped_column(Float, nullable=False)
    actual_amount: Mapped[float] = mapped_column(Float, nullable=False)
    variance: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class InventoryItemModel(Base):
    __tablename__ = "inventory_items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    school_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    item_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    total_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    used_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit: Mapped[str] = mapped_column(String(64), nullable=False)
    reorder_level: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)


class AuditLogModel(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timestamp: Mapped[str] = mapped_column(String(64), nullable=False)
    actor_name: Mapped[str] = mapped_column(String(255), nullable=False)
    actor_role: Mapped[str] = mapped_column(String(32), nullable=False)
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    school_id: Mapped[str | None] = mapped_column(String(64), nullable=True)


class NotificationModel(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    timestamp: Mapped[str] = mapped_column(String(64), nullable=False)
    read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    role_target: Mapped[str | None] = mapped_column(String(32), nullable=True)


class ProgramTargetModel(Base):
    __tablename__ = "program_targets"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default="DEFAULT")
    total_hours: Mapped[int] = mapped_column(Integer, default=72, nullable=False)
    weekly_hours: Mapped[int] = mapped_column(Integer, default=18, nullable=False)
    attendance_threshold: Mapped[int] = mapped_column(Integer, default=70, nullable=False)
    target_farmers_per_school: Mapped[int] = mapped_column(Integer, default=1500, nullable=False)
    target_samples_per_school: Mapped[int] = mapped_column(Integer, default=750, nullable=False)
    target_campaigns_per_school: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    budget_ceiling: Mapped[int] = mapped_column(Integer, default=500000, nullable=False)
    students_per_school: Mapped[int] = mapped_column(Integer, default=18, nullable=False)
    groups_per_school: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
