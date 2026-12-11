from typing import Any
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    identifier: str = Field(..., description="User ID (e.g., ARK-001) or Email")
    password: str
    role: str | None = None
    schoolId: str | None = None
    studentId: str | None = None
    partnerId: str | None = None


class UserOut(BaseModel):
    id: str
    userId: str
    name: str
    email: str
    role: str
    schoolId: str | None = None
    partnerId: str | None = None
    studentId: str | None = None
    title: str | None = None
    avatar: str | None = None


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class AttendanceSaveRequest(BaseModel):
    schoolId: str
    dayNumber: int
    attendanceMap: dict[str, str]


class BulkCertRequest(BaseModel):
    schoolId: str
    actorName: str = "Arkashine Super Admin"


class EligibilityUpdateRequest(BaseModel):
    items: list[dict[str, Any]]
    evaluator: str


class EnrollRequest(BaseModel):
    actorName: str = "Arkashine Admin"
