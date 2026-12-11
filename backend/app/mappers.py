from typing import Any
from .models import (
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


def user_to_dict(u: UserModel) -> dict[str, Any]:
    return {
        "id": u.id,
        "userId": u.user_id,
        "name": u.name,
        "email": u.email,
        "role": u.role,
        "schoolId": u.school_id,
        "partnerId": u.partner_id,
        "studentId": u.student_id,
        "title": u.title,
        "avatar": u.avatar,
    }


def partner_to_dict(p: PartnerModel) -> dict[str, Any]:
    return {
        "id": p.id,
        "name": p.name,
        "contactPerson": p.contact_person,
        "email": p.email,
        "phone": p.phone,
        "region": p.region,
        "schoolsAssigned": p.schools_assigned or [],
        "activeCohorts": p.active_cohorts,
        "complianceRate": p.compliance_rate,
    }


def school_to_dict(s: SchoolModel) -> dict[str, Any]:
    return {
        "id": s.id,
        "code": s.code,
        "name": s.name,
        "partnerId": s.partner_id,
        "principalName": s.principal_name,
        "principalEmail": s.principal_email,
        "principalPhone": s.principal_phone,
        "facultyName": s.faculty_name,
        "facultyPhone": s.faculty_phone,
        "city": s.city,
        "state": s.state,
        "pinCode": s.pin_code,
        "status": s.status,
        "eligibility": s.eligibility or {},
        "coordinates": s.coordinates or {"lat": 18.52, "lng": 73.85},
        "currentDay": s.current_day,
        "totalStudentsSelected": s.total_students_selected,
        "healthStatus": s.health_status,
        "bannerImage": s.banner_image,
        "createdAt": s.created_at,
    }


def student_to_dict(st: StudentModel) -> dict[str, Any]:
    return {
        "id": st.id,
        "schoolId": st.school_id,
        "name": st.name,
        "rollNo": st.roll_no,
        "gender": st.gender,
        "classGrade": st.class_grade,
        "groupNumber": st.group_number,
        "avatar": st.avatar,
        "selectionStage": st.selection_stage,
        "quizScore": st.quiz_score,
        "assignmentScore": st.assignment_score,
        "attendanceRate": st.attendance_rate,
        "totalPresentDays": st.total_present_days,
        "totalLoggedDays": st.total_logged_days,
        "modulesCompleted": st.modules_completed,
        "practicalsDone": st.practicals_done,
        "outreachFarmersCount": st.outreach_farmers_count,
        "soilSamplesTestedCount": st.soil_samples_tested_count,
        "capstoneSubmitted": st.capstone_submitted,
        "certificateStatus": st.certificate_status,
        "missingFields": st.missing_fields or [],
        "badgeIds": st.badge_ids or [],
        "certificateId": st.certificate_id,
        "verifiedQrHash": st.verified_qr_hash,
        "parentConsentSigned": st.parent_consent_signed,
        "parentConsentDate": st.parent_consent_date,
    }


def daily_log_to_dict(d: DailyLogModel) -> dict[str, Any]:
    return {
        "id": d.id,
        "schoolId": d.school_id,
        "date": d.date,
        "dayNumber": d.day_number,
        "facultyId": d.faculty_id,
        "facultyName": d.faculty_name,
        "moduleNumber": d.module_number,
        "moduleTitle": d.module_title,
        "topicsCovered": d.topics_covered or [],
        "learningDescription": d.learning_description,
        "sessionType": d.session_type,
        "hoursTaught": d.hours_taught,
        "plannedHours": d.planned_hours,
        "isDelayed": d.is_delayed,
        "delayReason": d.delay_reason,
        "status": d.status,
        "studentAttendance": d.student_attendance or {},
        "samplesTestedCount": d.samples_tested_count,
        "farmersReachedCount": d.farmers_reached_count,
        "campaignsCount": d.campaigns_count,
        "stockUsed": d.stock_used,
        "incidentNotes": d.incident_notes,
        "photos": d.photos or [],
        "principalRemarks": d.principal_remarks,
        "partnerRemarks": d.partner_remarks,
        "isLocked": d.is_locked,
        "submittedAt": d.submitted_at,
    }


def soil_sample_to_dict(s: SoilSampleModel) -> dict[str, Any]:
    return {
        "id": s.id,
        "sampleCode": s.sample_code,
        "schoolId": s.school_id,
        "studentId": s.student_id,
        "studentName": s.student_name,
        "groupNumber": s.group_number,
        "date": s.date,
        "village": s.village,
        "farmerName": s.farmer_name,
        "farmerPhone": s.farmer_phone,
        "cropType": s.crop_type,
        "parameters": s.parameters or {},
        "healthScore": s.health_score,
        "healthCategory": s.health_category,
        "reportStatus": s.report_status,
        "soiLenzDeviceId": s.soilenz_device_id,
    }


def outreach_to_dict(o: FarmerOutreachModel) -> dict[str, Any]:
    return {
        "id": o.id,
        "schoolId": o.school_id,
        "date": o.date,
        "groupNumber": o.group_number,
        "studentNames": o.student_names or [],
        "village": o.village,
        "farmerName": o.farmer_name,
        "phone": o.phone,
        "landAreaHectares": o.land_area_hectares,
        "primaryCrop": o.primary_crop,
        "soilSampleCode": o.soil_sample_code,
        "adviceGiven": o.advice_given,
        "status": o.status,
    }


def campaign_to_dict(c: CampaignModel) -> dict[str, Any]:
    return {
        "id": c.id,
        "schoolId": c.school_id,
        "date": c.date,
        "title": c.title,
        "village": c.village,
        "attendeesCount": c.attendees_count,
        "topicsCovered": c.topics_covered,
        "groupNumber": c.group_number,
        "photos": c.photos or [],
    }


def budget_to_dict(b: BudgetLineModel) -> dict[str, Any]:
    return {
        "id": b.id,
        "code": b.code,
        "category": b.category,
        "description": b.description,
        "plannedAmount": b.planned_amount,
        "actualAmount": b.actual_amount,
        "variance": b.variance,
        "status": b.status,
        "notes": b.notes,
    }


def inventory_to_dict(i: InventoryItemModel) -> dict[str, Any]:
    return {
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


def audit_to_dict(a: AuditLogModel) -> dict[str, Any]:
    return {
        "id": a.id,
        "timestamp": a.timestamp,
        "actorName": a.actor_name,
        "actorRole": a.actor_role,
        "action": a.action,
        "details": a.details,
        "schoolId": a.school_id,
    }


def notification_to_dict(n: NotificationModel) -> dict[str, Any]:
    all_roles = ["arkashine", "partner", "principal", "faculty", "student"]
    role_scope = [n.role_target] if n.role_target else all_roles
    return {
        "id": n.id,
        "title": n.title,
        "message": n.message,
        "type": n.type,
        "timestamp": n.timestamp,
        "read": n.read,
        "roleScope": role_scope,
    }


def targets_to_dict(t: ProgramTargetModel) -> dict[str, Any]:
    return {
        "totalHours": t.total_hours,
        "weeklyHours": t.weekly_hours,
        "attendanceThreshold": t.attendance_threshold,
        "targetFarmersPerSchool": t.target_farmers_per_school,
        "targetSamplesPerSchool": t.target_samples_per_school,
        "targetCampaignsPerSchool": t.target_campaigns_per_school,
        "budgetCeiling": t.budget_ceiling,
        "studentsPerSchool": t.students_per_school,
        "groupsPerSchool": t.groups_per_school,
    }
