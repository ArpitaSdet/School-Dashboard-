from sqlalchemy.orm import Session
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
from .security import hash_password


TEST_USER_SPECS = [
    {
        "id": "USR-ARK-01",
        "user_id": "ARK-001",
        "email": "sudha@arkashine.com",
        "password": "admin123",
        "name": "Dr. Sudha R. Karbari",
        "role": "arkashine",
        "school_id": None,
        "partner_id": None,
        "student_id": None,
        "title": "Co-Founder & CEO",
    },
    {
        "id": "USR-PTR-01",
        "user_id": "PTR-001",
        "email": "partner@jkyog.org",
        "password": "partner123",
        "name": "Dr. Sunita Deshmukh",
        "role": "partner",
        "school_id": None,
        "partner_id": "PARTNER-01",
        "student_id": None,
        "title": "State Lead, JKYOG Enabling Partner",
    },
    {
        "id": "USR-PRN-01",
        "user_id": "PRN-001",
        "email": "principal@stxaviersbaramati.edu.in",
        "password": "principal123",
        "name": "Fr. Thomas Matthew",
        "role": "principal",
        "school_id": "SCH-01",
        "partner_id": None,
        "student_id": None,
        "title": "Principal, St. Xavier's Model School",
    },
    {
        "id": "USR-FAC-01",
        "user_id": "FAC-001",
        "email": "anjali.patil@stxaviersbaramati.edu.in",
        "password": "faculty123",
        "name": "Dr. Anjali Patil",
        "role": "faculty",
        "school_id": "SCH-01",
        "partner_id": None,
        "student_id": None,
        "title": "Senior Faculty & Innovation Coordinator",
    },
    {
        "id": "USR-STU-01",
        "user_id": "STU-001",
        "email": "ananya.sharma@student.arkashine.org",
        "password": "student123",
        "name": "Ananya Sharma",
        "role": "student",
        "school_id": "SCH-01",
        "partner_id": None,
        "student_id": "SCH-01-STU-01",
        "title": "Class X-A • Group 1 Lead (Soil Explorers)",
    },
]


def _default_checklist(school_id: str) -> list[dict]:
    items = [
        ("CHK-1", "Dedicated lab workspace (>=400 sq ft)", "Space", "yes"),
        ("CHK-2", "Water sink & drainage for soil washing", "Infrastructure", "yes"),
        ("CHK-3", "Reliable electricity + inverter backup", "Infrastructure", "yes"),
        ("CHK-4", "Reagent lockbox & safety eyewash kit", "Safety", "yes"),
        ("CHK-5", "Nominated Science Faculty Coordinator", "People", "yes"),
        ("CHK-6", "Signed Tri-Party MoU (School, Arkashine, JKYOG Enabling Partner)", "Agreement", "yes"),
    ]
    if school_id == "SCH-06":
        items = [(cid, lbl, cat, "no") for cid, lbl, cat, _ in items]
    return [
        {"id": f"{school_id}-{cid}", "label": lbl, "category": cat, "status": st}
        for cid, lbl, cat, st in items
    ]


def seed_users(db: Session) -> None:
    """Ensure exactly one dedicated test login User ID exists per role."""
    for spec in TEST_USER_SPECS:
        existing = db.query(UserModel).filter(UserModel.user_id == spec["user_id"]).first()
        if not existing:
            db.add(
                UserModel(
                    id=spec["id"],
                    user_id=spec["user_id"],
                    email=spec["email"],
                    password_hash=hash_password(spec["password"]),
                    name=spec["name"],
                    role=spec["role"],
                    school_id=spec["school_id"],
                    partner_id=spec["partner_id"],
                    student_id=spec["student_id"],
                    title=spec["title"],
                    avatar=f"https://api.dicebear.com/9.x/initials/svg?seed={spec['name'].replace(' ', '%20')}",
                    is_active=True,
                )
            )
    db.commit()


def seed_program_data(db: Session, force_reset: bool = False) -> None:
    if not force_reset and db.query(SchoolModel).count() > 0:
        return

    if force_reset:
        for model in (
            StudentModel,
            DailyLogModel,
            SoilSampleModel,
            FarmerOutreachModel,
            CampaignModel,
            BudgetLineModel,
            InventoryItemModel,
            AuditLogModel,
            NotificationModel,
            SchoolModel,
            PartnerModel,
            ProgramTargetModel,
        ):
            db.query(model).delete()
        db.commit()

    # Program targets
    db.add(ProgramTargetModel(id="DEFAULT"))

    # Partners
    partners = [
        PartnerModel(
            id="PARTNER-01",
            name="JKYOG Enabling Partner (GreenHorizon Cluster)",
            contact_person="Dr. Sunita Deshmukh",
            email="partner@jkyog.org",
            phone="+91 98230 44521",
            region="Western & Central Zone (Maharashtra, MP, Haryana)",
            schools_assigned=["SCH-01", "SCH-03", "SCH-04"],
            active_cohorts=2,
            compliance_rate=94.2,
        ),
        PartnerModel(
            id="PARTNER-02",
            name="Sahyadri Rural Development Trust",
            contact_person="Rajesh K. Varma",
            email="rajesh.varma@sahyadritrust.in",
            phone="+91 94220 88192",
            region="Gujarat, Rajasthan & Southern Zone (Telangana)",
            schools_assigned=["SCH-02", "SCH-05", "SCH-06"],
            active_cohorts=1,
            compliance_rate=86.8,
        ),
    ]
    db.add_all(partners)

    # Schools
    schools = [
        SchoolModel(
            id="SCH-01",
            code="STX-BAR",
            name="St. Xavier’s Model Higher Secondary School",
            partner_id="PARTNER-01",
            principal_name="Fr. Thomas Matthew",
            principal_email="principal@stxaviersbaramati.edu.in",
            principal_phone="+91 98221 44550",
            faculty_name="Dr. Anjali Patil (M.Sc. Chemistry)",
            faculty_phone="+91 98901 22345",
            city="Baramati",
            state="Maharashtra",
            pin_code="413102",
            status="Running",
            health_status="healthy",
            current_day=20,
            total_students_selected=18,
            coordinates={"lat": 18.1517, "lng": 74.5770},
            banner_image="assets/images/hero-banner.webp",
            created_at="2026-05-10",
            eligibility={
                "score": 96,
                "result": "Eligible",
                "evaluatedAt": "2026-05-15",
                "evaluatedBy": "Dr. Sunita Deshmukh",
                "conditionsList": [],
                "rejectionReasons": [],
                "items": _default_checklist("SCH-01"),
            },
        ),
        SchoolModel(
            id="SCH-02",
            code="VKV-AND",
            name="Vidyasagar Krishi Vidyapeeth",
            partner_id="PARTNER-02",
            principal_name="Dr. Bhavesh Bhatt",
            principal_email="bhatt.b@vidyasagar-anand.edu.in",
            principal_phone="+91 98795 33411",
            faculty_name="Prof. Ramesh Solanki (M.Sc. Botany)",
            faculty_phone="+91 98251 66782",
            city="Anand",
            state="Gujarat",
            pin_code="388001",
            status="Running",
            health_status="attention",
            current_day=21,
            total_students_selected=18,
            coordinates={"lat": 22.5645, "lng": 72.9289},
            banner_image="assets/images/module-soil-testing.webp",
            created_at="2026-05-12",
            eligibility={
                "score": 91,
                "result": "Eligible",
                "evaluatedAt": "2026-05-16",
                "evaluatedBy": "Rajesh K. Varma",
                "conditionsList": [],
                "rejectionReasons": [],
                "items": _default_checklist("SCH-02"),
            },
        ),
        SchoolModel(
            id="SCH-03",
            code="KV1-HSH",
            name="Kendriya Vidyalaya No. 1 Narmadapuram",
            partner_id="PARTNER-01",
            principal_name="Smt. Kamla Srivastav",
            principal_email="principal.kv1hoshangabad@gov.in",
            principal_phone="+91 94250 11984",
            faculty_name="Shri Vikram Sharma (PGT Biology)",
            faculty_phone="+91 94065 88921",
            city="Narmadapuram",
            state="Madhya Pradesh",
            pin_code="461001",
            status="Running",
            health_status="healthy",
            current_day=19,
            total_students_selected=18,
            coordinates={"lat": 22.7519, "lng": 77.7289},
            banner_image="assets/images/module-sample-collection.webp",
            created_at="2026-05-14",
            eligibility={
                "score": 100,
                "result": "Eligible",
                "evaluatedAt": "2026-05-18",
                "evaluatedBy": "Dr. Sunita Deshmukh",
                "conditionsList": [],
                "rejectionReasons": [],
                "items": _default_checklist("SCH-03"),
            },
        ),
        SchoolModel(
            id="SCH-04",
            code="PPS-KAR",
            name="Pragati Public Senior Secondary School",
            partner_id="PARTNER-01",
            principal_name="Col. (Retd.) R. S. Malik",
            principal_email="director@pragatipublic.edu.in",
            principal_phone="+91 98120 77610",
            faculty_name="Dr. Neeraj Gill (Ph.D. Agronomy)",
            faculty_phone="+91 98135 44109",
            city="Karnal",
            state="Haryana",
            pin_code="132001",
            status="Lab_Setup",
            health_status="healthy",
            current_day=0,
            total_students_selected=18,
            coordinates={"lat": 29.6857, "lng": 76.9905},
            banner_image="assets/images/module-agri-science.webp",
            created_at="2026-05-20",
            eligibility={
                "score": 83,
                "result": "Eligible_With_Conditions",
                "evaluatedAt": "2026-05-25",
                "evaluatedBy": "Dr. Sunita Deshmukh",
                "conditionsList": ["Complete emergency eyewash installation"],
                "rejectionReasons": [],
                "items": _default_checklist("SCH-04"),
            },
        ),
    ]
    db.add_all(schools)

    # Students (18 per running school)
    first_names = [
        "Ananya Sharma", "Aarav Kulkarni", "Diya Deshmukh", "Vihaan Joshi", "Ishaan Verma",
        "Kavya Nair", "Rohan Patil", "Meera Iyer", "Aditya Menon", "Sanya Gupta",
        "Arjun Reddy", "Neha Choudhary", "Pranav Bhat", "Tanvi Rao", "Siddharth Kapoor",
        "Pooja Pawar", "Karan Malhotra", "Riya Sawant",
    ]
    for sch in [schools[0], schools[1], schools[2]]:
        for idx, name in enumerate(first_names, start=1):
            attendance = 94 if idx % 6 != 0 else 68
            status = "Issued" if idx <= 6 and attendance >= 80 else ("Eligible" if attendance >= 80 else "Not_Eligible")
            db.add(
                StudentModel(
                    id=f"{sch.id}-STU-{idx:02d}",
                    school_id=sch.id,
                    name=name,
                    roll_no=f"{sch.code}-{idx:03d}",
                    gender="Female" if idx % 2 == 1 else "Male",
                    class_grade="X" if idx <= 10 else "IX",
                    group_number=((idx - 1) % 5) + 1,
                    avatar=f"https://api.dicebear.com/9.x/initials/svg?seed={name.replace(' ', '%20')}",
                    selection_stage="Selected",
                    quiz_score=84 + (idx % 14),
                    assignment_score=82 + (idx % 15),
                    attendance_rate=attendance,
                    total_present_days=round(sch.current_day * attendance / 100),
                    total_logged_days=sch.current_day,
                    modules_completed=4,
                    practicals_done=7 + (idx % 3),
                    outreach_farmers_count=5 + (idx % 4),
                    soil_samples_tested_count=10 + (idx % 6),
                    capstone_submitted=idx <= 12,
                    certificate_status=status,
                    missing_fields=[] if attendance >= 80 else ["Attendance < 80%"],
                    badge_ids=["badge_soil_explorer", "badge_lab_pro"],
                    certificate_id=f"SIL-2026-{sch.code}-{idx:03d}" if status == "Issued" else None,
                    verified_qr_hash=f"qr-{sch.id}-{idx:03d}" if status == "Issued" else None,
                    parent_consent_signed=True,
                    parent_consent_date="2026-05-08",
                )
            )

    # Daily Logs for Running schools
    for sch in [schools[0], schools[1], schools[2]]:
        stu_ids = [f"{sch.id}-STU-{i:02d}" for i in range(1, 19)]
        for day in range(1, sch.current_day + 1):
            attendance_map = {sid: ("absent" if (day + i) % 17 == 0 else "present") for i, sid in enumerate(stu_ids)}
            db.add(
                DailyLogModel(
                    id=f"LOG-{sch.id}-D{day}",
                    school_id=sch.id,
                    date=f"2026-06-{day:02d}",
                    day_number=day,
                    faculty_id="USR-FAC-01",
                    faculty_name=sch.faculty_name,
                    module_number=min(4, ((day - 1) // 5) + 1),
                    module_title=f"Module {min(4, ((day - 1) // 5) + 1)}: Hands-on Soil Testing & Farmer Advisory",
                    topics_covered=["SoiLENZ Calibration", "Sample Prep", "Farmer Advisory"],
                    learning_description="Practical lab analysis and village farm sample diagnostics.",
                    session_type="Practical" if day > 5 else "Theory",
                    hours_taught=2.5,
                    planned_hours=2.5,
                    is_delayed=False,
                    status="On_Time",
                    student_attendance=attendance_map,
                    samples_tested_count=12,
                    farmers_reached_count=15,
                    campaigns_count=1,
                    stock_used="Standard SoiLENZ extraction reagent (25ml)",
                    photos=["assets/images/module-soil-testing.webp"],
                    principal_remarks="Verified and endorsed." if day < sch.current_day else None,
                    is_locked=False,
                    submitted_at=f"2026-06-{day:02d}T16:30:00Z",
                )
            )

    # Soil samples
    db.add_all([
        SoilSampleModel(
            id="SMP-01",
            sample_code="SLZ-BAR-001",
            school_id="SCH-01",
            student_id="SCH-01-STU-01",
            student_name="Ananya Sharma",
            group_number=1,
            date="2026-06-15",
            village="Malegaon Budruk",
            farmer_name="Shri Rameshwar Jagtap",
            farmer_phone="+91 98220 11221",
            crop_type="Sugarcane",
            parameters={"pH": 7.1, "ec": 0.42, "organicCarbon": 0.68, "nitrogen": 255, "phosphorus": 24, "potassium": 290, "moisture": 19},
            health_score=86,
            health_category="Good",
            report_status="Delivered",
            soilenz_device_id="SLZ-2026-01",
        ),
        SoilSampleModel(
            id="SMP-02",
            sample_code="SLZ-AND-001",
            school_id="SCH-02",
            student_id="SCH-02-STU-01",
            student_name="Ananya Sharma",
            group_number=1,
            date="2026-06-16",
            village="Karamsad",
            farmer_name="Shri Harshad Patel",
            farmer_phone="+91 98790 22334",
            crop_type="Tobacco & Bajra",
            parameters={"pH": 7.6, "ec": 0.55, "organicCarbon": 0.52, "nitrogen": 210, "phosphorus": 18, "potassium": 265, "moisture": 16},
            health_score=74,
            health_category="Moderate",
            report_status="Generated",
            soilenz_device_id="SLZ-2026-02",
        ),
    ])

    # Outreach & Campaigns
    db.add(
        FarmerOutreachModel(
            id="OUT-01",
            school_id="SCH-01",
            date="2026-06-15",
            group_number=1,
            student_names=["Ananya Sharma", "Aarav Kulkarni"],
            village="Malegaon Budruk",
            farmer_name="Shri Rameshwar Jagtap",
            phone="+91 98220 11221",
            land_area_hectares=2.4,
            primary_crop="Sugarcane",
            soil_sample_code="SLZ-BAR-001",
            advice_given="Apply 2 tonnes vermicompost/acre and reduce excess Urea by 15%.",
            status="Completed",
        )
    )
    db.add(
        CampaignModel(
            id="CMP-01",
            school_id="SCH-01",
            date="2026-06-18",
            title="Malegaon Gram Panchayat Soil Health Camp",
            village="Malegaon Budruk",
            attendees_count=65,
            topics_covered="Soil pH balance, organic carbon restoration, SoiLENZ live demo",
            group_number=1,
            photos=["assets/images/farmer-outreach.webp"],
        )
    )

    # Budget & Inventory
    db.add(
        BudgetLineModel(
            id="BDG-01",
            code="SIL-EQ-01",
            category="Lab Hardware",
            description="SoiLENZ Handheld Soil Scanners & Probe Kits",
            planned_amount=180000,
            actual_amount=172500,
            variance=7500,
            status="Within_Budget",
            notes="Delivered to all Phase 1 labs",
        )
    )
    db.add(
        InventoryItemModel(
            id="INV-01",
            school_id="SCH-01",
            item_name="SoiLENZ Multi-Parameter Handheld Scanner",
            category="Device",
            total_quantity=6,
            used_quantity=5,
            unit="Units",
            reorder_level=2,
            status="Adequate",
        )
    )

    # Audit & Notifications
    db.add(
        AuditLogModel(
            id="AUD-01",
            timestamp="2026-06-19T10:00:00Z",
            actor_name="Dr. Sudha R. Karbari",
            actor_role="arkashine",
            action="DATABASE_SEEDED",
            details="PostgreSQL/SQLAlchemy database initialized with test users and cohort data.",
            school_id="SCH-01",
        )
    )
    db.add(
        NotificationModel(
            id="NOTIF-01",
            title="FastAPI + Database Connected",
            message="All 5 test role portals are live and backed by the backend database.",
            type="success",
            timestamp="2026-06-20T09:00:00Z",
            read=False,
            role_target=None,
        )
    )

    db.commit()


def seed_all(db: Session) -> None:
    seed_users(db)
    seed_program_data(db, force_reset=False)
