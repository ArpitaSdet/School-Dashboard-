from datetime import datetime, timezone
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_active_dialect, get_db
from ..mappers import (
    audit_to_dict,
    budget_to_dict,
    campaign_to_dict,
    daily_log_to_dict,
    notification_to_dict,
    outreach_to_dict,
    partner_to_dict,
    school_to_dict,
    soil_sample_to_dict,
    student_to_dict,
    targets_to_dict,
)
from ..models import (
    AuditLogModel,
    BudgetLineModel,
    CampaignModel,
    DailyLogModel,
    FarmerOutreachModel,
    InventoryItemModel,
    NotificationModel,
    PartnerModel,
    ProgramTargetModel,
    SchoolModel,
    SoilSampleModel,
    StudentModel,
    UserModel,
)
from ..schemas import (
    AttendanceSaveRequest,
    BulkCertRequest,
    EligibilityUpdateRequest,
    EnrollRequest,
)
from ..security import get_current_user
from ..seed import seed_program_data

router = APIRouter(prefix="/api", tags=["Dashboard Data"])


def _upsert_json(db: Session, model_cls, obj_id: str, values: dict[str, Any]):
    row = db.query(model_cls).filter(model_cls.id == obj_id).first()
    if row:
        for k, v in values.items():
            setattr(row, k, v)
    else:
        row = model_cls(id=obj_id, **values)
        db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    user_count = db.query(UserModel).count()
    school_count = db.query(SchoolModel).count()
    return {
        "status": "ok",
        "database": get_active_dialect(),
        "usersSeeded": user_count,
        "schoolsCount": school_count,
    }


@router.get("/bootstrap")
def bootstrap_data(db: Session = Depends(get_db)):
    """Load complete dataset from PostgreSQL/SQL DB for initial dashboard hydration."""
    target_row = db.query(ProgramTargetModel).first()
    return {
        "schools": [school_to_dict(x) for x in db.query(SchoolModel).all()],
        "partners": [partner_to_dict(x) for x in db.query(PartnerModel).all()],
        "students": [student_to_dict(x) for x in db.query(StudentModel).all()],
        "dailyLogs": [daily_log_to_dict(x) for x in db.query(DailyLogModel).all()],
        "soilSamples": [soil_sample_to_dict(x) for x in db.query(SoilSampleModel).all()],
        "outreach": [outreach_to_dict(x) for x in db.query(FarmerOutreachModel).all()],
        "campaigns": [campaign_to_dict(x) for x in db.query(CampaignModel).all()],
        "budget": [budget_to_dict(x) for x in db.query(BudgetLineModel).all()],
        "inventory": [
            {
                "id": i.id,
                "schoolId": i.school_id,
                "itemName": i.item_name,
                "category": i.category,
                "totalQuantity": i.total_quantity,
                "usedQuantity": i.used_quantity,
                "unit": i.unit,
                "reorderLevel": i.reorder_level,
                "status": i.status,
            }
            for i in db.query(InventoryItemModel).all()
        ],
        "auditLogs": [audit_to_dict(x) for x in db.query(AuditLogModel).order_by(AuditLogModel.timestamp.desc()).all()],
        "notifications": [notification_to_dict(x) for x in db.query(NotificationModel).all()],
        "targets": targets_to_dict(target_row) if target_row else {},
    }


@router.post("/reset")
def reset_database(db: Session = Depends(get_db)):
    seed_program_data(db, force_reset=True)
    return {"success": True, "message": "Database reset to initial seed state."}


# --- SCHOOLS ---
@router.get("/schools")
def list_schools(db: Session = Depends(get_db)):
    return [school_to_dict(s) for s in db.query(SchoolModel).all()]


@router.post("/schools")
def upsert_school(payload: dict[str, Any], db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    school_id = payload.get("id") or f"SCH-{db.query(SchoolModel).count() + 1:02d}"
    row = _upsert_json(
        db,
        SchoolModel,
        school_id,
        {
            "code": payload.get("code", school_id),
            "name": payload["name"],
            "partner_id": payload.get("partnerId", "PARTNER-01"),
            "principal_name": payload.get("principalName", ""),
            "principal_email": payload.get("principalEmail", ""),
            "principal_phone": payload.get("principalPhone", ""),
            "faculty_name": payload.get("facultyName", ""),
            "faculty_phone": payload.get("facultyPhone", ""),
            "city": payload.get("city", ""),
            "state": payload.get("state", ""),
            "pin_code": payload.get("pinCode", ""),
            "status": payload.get("status", "Running"),
            "eligibility": payload.get("eligibility", {}),
            "coordinates": payload.get("coordinates", {"lat": 18.52, "lng": 73.85}),
            "current_day": payload.get("currentDay", 1),
            "total_students_selected": payload.get("totalStudentsSelected", 18),
            "health_status": payload.get("healthStatus", "healthy"),
            "banner_image": payload.get("bannerImage", "assets/images/hero-banner.webp"),
            "created_at": payload.get("createdAt", datetime.now(timezone.utc).date().isoformat()),
        },
    )
    return school_to_dict(row)


@router.post("/schools/{school_id}/eligibility")
def update_eligibility(school_id: str, req: EligibilityUpdateRequest, db: Session = Depends(get_db)):
    school = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()
    if not school:
        raise HTTPException(status_code=404, detail="School not found")
    yes_count = sum(1 for item in req.items if item.get("status") == "yes")
    score = round((yes_count / max(1, len(req.items))) * 100)
    result = "Eligible" if score >= 90 else ("Eligible_With_Conditions" if score >= 70 else "Not_Eligible")
    school.eligibility = {
        **(school.eligibility or {}),
        "items": req.items,
        "score": score,
        "result": result,
        "evaluatedBy": req.evaluator,
        "evaluatedAt": datetime.now(timezone.utc).date().isoformat(),
    }
    db.commit()
    db.refresh(school)
    return school_to_dict(school)


@router.post("/schools/{school_id}/enroll")
def enroll_school(school_id: str, req: EnrollRequest, db: Session = Depends(get_db)):
    school = db.query(SchoolModel).filter(SchoolModel.id == school_id).first()
    if not school:
        raise HTTPException(status_code=404, detail="School not found")
    if school.status in ("Approved", "Lab_Setup"):
        school.status = "Enrolled"
    elif school.status == "Enrolled":
        school.status = "Running"
        school.current_day = 1
    db.add(
        AuditLogModel(
            id=f"AUD-{int(datetime.now(timezone.utc).timestamp() * 1000)}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            actor_name=req.actorName,
            actor_role="arkashine",
            action="SCHOOL_STATUS_ADVANCED",
            details=f"Advanced {school.name} to status: {school.status}",
            school_id=school.id,
        )
    )
    db.commit()
    db.refresh(school)
    return {"success": True, "message": f"School successfully moved to {school.status}", "school": school_to_dict(school)}


# --- PARTNERS ---
@router.get("/partners")
def list_partners(db: Session = Depends(get_db)):
    return [partner_to_dict(p) for p in db.query(PartnerModel).all()]


@router.post("/partners")
def upsert_partner(payload: dict[str, Any], db: Session = Depends(get_db)):
    pid = payload.get("id") or f"PARTNER-{db.query(PartnerModel).count() + 1:02d}"
    row = _upsert_json(
        db,
        PartnerModel,
        pid,
        {
            "name": payload["name"],
            "contact_person": payload.get("contactPerson", ""),
            "email": payload.get("email", ""),
            "phone": payload.get("phone", ""),
            "region": payload.get("region", ""),
            "schools_assigned": payload.get("schoolsAssigned", []),
            "active_cohorts": payload.get("activeCohorts", 1),
            "compliance_rate": payload.get("complianceRate", 95.0),
        },
    )
    return partner_to_dict(row)


# --- STUDENTS ---
@router.get("/students")
def list_students(schoolId: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(StudentModel)
    if schoolId:
        q = q.filter(StudentModel.school_id == schoolId)
    return [student_to_dict(s) for s in q.all()]


@router.post("/students")
def upsert_student(payload: dict[str, Any], db: Session = Depends(get_db)):
    sid = payload["id"]
    row = _upsert_json(
        db,
        StudentModel,
        sid,
        {
            "school_id": payload["schoolId"],
            "name": payload["name"],
            "roll_no": payload["rollNo"],
            "gender": payload.get("gender", "Female"),
            "class_grade": payload.get("classGrade", "X"),
            "group_number": payload.get("groupNumber", 1),
            "avatar": payload.get("avatar", ""),
            "selection_stage": payload.get("selectionStage", "Selected"),
            "quiz_score": payload.get("quizScore", 0),
            "assignment_score": payload.get("assignmentScore", 0),
            "attendance_rate": payload.get("attendanceRate", 100),
            "total_present_days": payload.get("totalPresentDays", 0),
            "total_logged_days": payload.get("totalLoggedDays", 0),
            "modules_completed": payload.get("modulesCompleted", 0),
            "practicals_done": payload.get("practicalsDone", 0),
            "outreach_farmers_count": payload.get("outreachFarmersCount", 0),
            "soil_samples_tested_count": payload.get("soilSamplesTestedCount", 0),
            "capstone_submitted": payload.get("capstoneSubmitted", False),
            "certificate_status": payload.get("certificateStatus", "Incomplete_Data"),
            "missing_fields": payload.get("missingFields", []),
            "badge_ids": payload.get("badgeIds", []),
            "certificate_id": payload.get("certificateId"),
            "verified_qr_hash": payload.get("verifiedQrHash"),
            "parent_consent_signed": payload.get("parentConsentSigned", True),
            "parent_consent_date": payload.get("parentConsentDate"),
        },
    )
    return student_to_dict(row)


@router.post("/students/{student_id}/certificate")
def issue_certificate(student_id: str, db: Session = Depends(get_db)):
    stu = db.query(StudentModel).filter(StudentModel.id == student_id).first()
    if not stu:
        raise HTTPException(status_code=404, detail="Student not found")
    stu.certificate_status = "Issued"
    stu.certificate_id = stu.certificate_id or f"SIL-2026-{stu.roll_no}"
    stu.verified_qr_hash = stu.verified_qr_hash or f"qr-{stu.id}"
    db.commit()
    db.refresh(stu)
    return {"success": True, "message": "Young Soil Scientist Certificate issued.", "student": student_to_dict(stu)}


@router.post("/students/bulk-certificates")
def bulk_issue_certificates(req: BulkCertRequest, db: Session = Depends(get_db)):
    students = db.query(StudentModel).filter(StudentModel.school_id == req.schoolId, StudentModel.certificate_status == "Eligible").all()
    for stu in students:
        stu.certificate_status = "Issued"
        stu.certificate_id = stu.certificate_id or f"SIL-2026-{stu.roll_no}"
        stu.verified_qr_hash = stu.verified_qr_hash or f"qr-{stu.id}"
    db.commit()
    return {"count": len(students), "message": f"Issued {len(students)} certificates."}


# --- DAILY LOGS & ATTENDANCE ---
@router.get("/daily-logs")
def list_daily_logs(schoolId: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(DailyLogModel)
    if schoolId:
        q = q.filter(DailyLogModel.school_id == schoolId)
    return [daily_log_to_dict(d) for d in q.all()]


@router.post("/daily-logs")
def upsert_daily_log(payload: dict[str, Any], db: Session = Depends(get_db)):
    log_id = payload.get("id") or f"LOG-{payload['schoolId']}-D{payload['dayNumber']}"
    row = _upsert_json(
        db,
        DailyLogModel,
        log_id,
        {
            "school_id": payload["schoolId"],
            "date": payload.get("date", datetime.now(timezone.utc).date().isoformat()),
            "day_number": payload["dayNumber"],
            "faculty_id": payload.get("facultyId", "USR-FAC-01"),
            "faculty_name": payload.get("facultyName", "Faculty"),
            "module_number": payload.get("moduleNumber", 1),
            "module_title": payload.get("moduleTitle", "Lab Session"),
            "topics_covered": payload.get("topicsCovered", []),
            "learning_description": payload.get("learningDescription"),
            "session_type": payload.get("sessionType", "Practical"),
            "hours_taught": payload.get("hoursTaught", 2.5),
            "planned_hours": payload.get("plannedHours", 2.5),
            "is_delayed": payload.get("isDelayed", False),
            "delay_reason": payload.get("delayReason"),
            "status": payload.get("status", "On_Time"),
            "student_attendance": payload.get("studentAttendance", {}),
            "samples_tested_count": payload.get("samplesTestedCount", 0),
            "farmers_reached_count": payload.get("farmersReachedCount", 0),
            "campaigns_count": payload.get("campaignsCount", 0),
            "stock_used": payload.get("stockUsed", ""),
            "incident_notes": payload.get("incidentNotes"),
            "photos": payload.get("photos", []),
            "principal_remarks": payload.get("principalRemarks"),
            "partner_remarks": payload.get("partnerRemarks"),
            "is_locked": payload.get("isLocked", False),
            "submitted_at": payload.get("submittedAt", datetime.now(timezone.utc).isoformat()),
        },
    )
    return daily_log_to_dict(row)


@router.post("/daily-logs/attendance")
def save_attendance(req: AttendanceSaveRequest, db: Session = Depends(get_db)):
    log_id = f"LOG-{req.schoolId}-D{req.dayNumber}"
    row = db.query(DailyLogModel).filter(DailyLogModel.school_id == req.schoolId, DailyLogModel.day_number == req.dayNumber).first()
    if row:
        row.student_attendance = req.attendanceMap
        row.status = "On_Time"
        row.submitted_at = datetime.now(timezone.utc).isoformat()
    else:
        row = DailyLogModel(
            id=log_id,
            school_id=req.schoolId,
            date=datetime.now(timezone.utc).date().isoformat(),
            day_number=req.dayNumber,
            faculty_id="USR-FAC-01",
            faculty_name="Dr. Anjali Patil",
            module_number=min(4, ((req.dayNumber - 1) // 5) + 1),
            module_title="Hands-on Soil Testing",
            topics_covered=["Daily Attendance & Sample Prep"],
            session_type="Practical",
            hours_taught=2.5,
            planned_hours=2.5,
            is_delayed=False,
            status="On_Time",
            student_attendance=req.attendanceMap,
            samples_tested_count=12,
            farmers_reached_count=15,
            campaigns_count=1,
            stock_used="Standard reagents",
            photos=["assets/images/module-soil-testing.webp"],
            is_locked=False,
            submitted_at=datetime.now(timezone.utc).isoformat(),
        )
        db.add(row)
    db.commit()

    total = max(1, len(req.attendanceMap))
    present = sum(1 for v in req.attendanceMap.values() if v == "present")
    late = sum(1 for v in req.attendanceMap.values() if v == "late")
    absent = sum(1 for v in req.attendanceMap.values() if v == "absent")
    rate = round(((present + late * 0.5) / total) * 100)
    return {"success": True, "stats": {"present": present, "absent": absent, "late": late, "rate": rate}}


# --- SOIL SAMPLES, OUTREACH, CAMPAIGNS ---
@router.get("/soil-samples")
def list_soil_samples(schoolId: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(SoilSampleModel)
    if schoolId:
        q = q.filter(SoilSampleModel.school_id == schoolId)
    return [soil_sample_to_dict(s) for s in q.all()]


@router.post("/soil-samples")
def upsert_soil_sample(payload: dict[str, Any], db: Session = Depends(get_db)):
    sid = payload.get("id") or f"SMP-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    row = _upsert_json(
        db,
        SoilSampleModel,
        sid,
        {
            "sample_code": payload.get("sampleCode", sid),
            "school_id": payload["schoolId"],
            "student_id": payload.get("studentId", "SCH-01-STU-01"),
            "student_name": payload.get("studentName", "Student"),
            "group_number": payload.get("groupNumber", 1),
            "date": payload.get("date", datetime.now(timezone.utc).date().isoformat()),
            "village": payload.get("village", ""),
            "farmer_name": payload.get("farmerName", ""),
            "farmer_phone": payload.get("farmerPhone", ""),
            "crop_type": payload.get("cropType", "Sugarcane"),
            "parameters": payload.get("parameters", {}),
            "health_score": payload.get("healthScore", 80),
            "health_category": payload.get("healthCategory", "Good"),
            "report_status": payload.get("reportStatus", "Generated"),
            "soilenz_device_id": payload.get("soiLenzDeviceId", "SLZ-2026-01"),
        },
    )
    return soil_sample_to_dict(row)


@router.get("/outreach")
def list_outreach(schoolId: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(FarmerOutreachModel)
    if schoolId:
        q = q.filter(FarmerOutreachModel.school_id == schoolId)
    return [outreach_to_dict(o) for o in q.all()]


@router.post("/outreach")
def upsert_outreach(payload: dict[str, Any], db: Session = Depends(get_db)):
    oid = payload.get("id") or f"OUT-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    row = _upsert_json(
        db,
        FarmerOutreachModel,
        oid,
        {
            "school_id": payload["schoolId"],
            "date": payload.get("date", datetime.now(timezone.utc).date().isoformat()),
            "group_number": payload.get("groupNumber", 1),
            "student_names": payload.get("studentNames", []),
            "village": payload.get("village", ""),
            "farmer_name": payload.get("farmerName", ""),
            "phone": payload.get("phone", ""),
            "land_area_hectares": payload.get("landAreaHectares", 1.0),
            "primary_crop": payload.get("primaryCrop", ""),
            "soil_sample_code": payload.get("soilSampleCode"),
            "advice_given": payload.get("adviceGiven", ""),
            "status": payload.get("status", "Completed"),
        },
    )
    return outreach_to_dict(row)


@router.get("/campaigns")
def list_campaigns(schoolId: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(CampaignModel)
    if schoolId:
        q = q.filter(CampaignModel.school_id == schoolId)
    return [campaign_to_dict(c) for c in q.all()]


@router.post("/campaigns")
def upsert_campaign(payload: dict[str, Any], db: Session = Depends(get_db)):
    cid = payload.get("id") or f"CMP-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    row = _upsert_json(
        db,
        CampaignModel,
        cid,
        {
            "school_id": payload["schoolId"],
            "date": payload.get("date", datetime.now(timezone.utc).date().isoformat()),
            "title": payload.get("title", ""),
            "village": payload.get("village", ""),
            "attendees_count": payload.get("attendeesCount", 0),
            "topics_covered": payload.get("topicsCovered", ""),
            "group_number": payload.get("groupNumber", 1),
            "photos": payload.get("photos", []),
        },
    )
    return campaign_to_dict(row)


# --- BUDGET, INVENTORY, AUDIT, NOTIFICATIONS, TARGETS ---
@router.post("/budget")
def upsert_budget(payload: dict[str, Any], db: Session = Depends(get_db)):
    bid = payload.get("id") or f"BDG-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    row = _upsert_json(
        db,
        BudgetLineModel,
        bid,
        {
            "code": payload.get("code", bid),
            "category": payload.get("category", "General"),
            "description": payload.get("description", ""),
            "planned_amount": payload.get("plannedAmount", 0),
            "actual_amount": payload.get("actualAmount", 0),
            "variance": payload.get("variance", 0),
            "status": payload.get("status", "Within_Budget"),
            "notes": payload.get("notes"),
        },
    )
    return budget_to_dict(row)


@router.post("/inventory")
def upsert_inventory(payload: dict[str, Any], db: Session = Depends(get_db)):
    iid = payload.get("id") or f"INV-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    row = _upsert_json(
        db,
        InventoryItemModel,
        iid,
        {
            "school_id": payload["schoolId"],
            "item_name": payload["itemName"],
            "category": payload.get("category", "Device"),
            "total_quantity": payload.get("totalQuantity", 0),
            "used_quantity": payload.get("usedQuantity", 0),
            "unit": payload.get("unit", "Units"),
            "reorder_level": payload.get("reorderLevel", 1),
            "status": payload.get("status", "Adequate"),
        },
    )
    return {
        "id": row.id,
        "schoolId": row.school_id,
        "itemName": row.item_name,
        "category": row.category,
        "totalQuantity": row.total_quantity,
        "usedQuantity": row.used_quantity,
        "unit": row.unit,
        "reorderLevel": row.reorder_level,
        "status": row.status,
    }


@router.post("/audit-logs")
def add_audit_log(payload: dict[str, Any], db: Session = Depends(get_db)):
    aid = payload.get("id") or f"AUD-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    row = _upsert_json(
        db,
        AuditLogModel,
        aid,
        {
            "timestamp": payload.get("timestamp", datetime.now(timezone.utc).isoformat()),
            "actor_name": payload.get("actorName", "User"),
            "actor_role": payload.get("actorRole", "arkashine"),
            "action": payload.get("action", "ACTION"),
            "details": payload.get("details", ""),
            "school_id": payload.get("schoolId"),
        },
    )
    return audit_to_dict(row)


@router.post("/notifications/{notif_id}/read")
def mark_notification_read(notif_id: str, db: Session = Depends(get_db)):
    row = db.query(NotificationModel).filter(NotificationModel.id == notif_id).first()
    if row:
        row.read = True
        db.commit()
    return {"success": True}


@router.put("/targets")
def update_targets(payload: dict[str, Any], db: Session = Depends(get_db)):
    row = _upsert_json(
        db,
        ProgramTargetModel,
        "DEFAULT",
        {
            "total_hours": payload.get("totalHours", 72),
            "weekly_hours": payload.get("weeklyHours", 18),
            "attendance_threshold": payload.get("attendanceThreshold", 70),
            "target_farmers_per_school": payload.get("targetFarmersPerSchool", 1500),
            "target_samples_per_school": payload.get("targetSamplesPerSchool", 750),
            "target_campaigns_per_school": payload.get("targetCampaignsPerSchool", 30),
            "budget_ceiling": payload.get("budgetCeiling", 500000),
            "students_per_school": payload.get("studentsPerSchool", 18),
            "groups_per_school": payload.get("groupsPerSchool", 5),
        },
    )
    return targets_to_dict(row)
