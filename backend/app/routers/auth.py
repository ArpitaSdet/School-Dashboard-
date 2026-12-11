from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from ..database import get_db
from ..mappers import user_to_dict
from ..models import UserModel
from ..schemas import LoginRequest, LoginResponse, UserOut
from ..security import create_access_token, get_current_user, verify_password

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.get("/test-users", response_model=list[UserOut])
def list_test_users(db: Session = Depends(get_db)):
    """Return the seeded test user IDs (one per role) for login verification."""
    users = db.query(UserModel).filter(UserModel.is_active.is_(True)).order_by(UserModel.id).all()
    return [user_to_dict(u) for u in users]


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    ident = payload.identifier.strip().lower()
    user = (
        db.query(UserModel)
        .filter(
            UserModel.is_active.is_(True),
            or_(
                func.lower(UserModel.user_id) == ident,
                func.lower(UserModel.email) == ident,
            ),
        )
        .first()
    )

    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid User ID / Email or password.",
        )

    if payload.role and user.role != payload.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User ID {user.user_id} is registered for role '{user.role}', not '{payload.role}'. Please select the matching portal.",
        )

    user_dict = user_to_dict(user)
    if payload.schoolId:
        user_dict["schoolId"] = payload.schoolId
    if payload.studentId:
        user_dict["studentId"] = payload.studentId
    if payload.partnerId:
        user_dict["partnerId"] = payload.partnerId

    token = create_access_token(
        {
            "sub": user.id,
            "userId": user.user_id,
            "role": user.role,
            "email": user.email,
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user_dict,
    }


@router.get("/me", response_model=UserOut)
def get_me(current_user: UserModel = Depends(get_current_user)):
    return user_to_dict(current_user)
