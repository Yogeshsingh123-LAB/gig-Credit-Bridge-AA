from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.core.config import settings
from app.db.session import get_db
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import register_user, authenticate_user, create_user_token, get_user_by_email
from app.api.deps import get_current_user
from app.models.user import User
from app.services.identity.identity_service import IdentityService

router = APIRouter()
identity_service = IdentityService()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Register User")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """
    Registers a new WORKER or LENDER user and creates their role profile atomically.
    Public registration for ADMIN role is blocked.
    """
    user = register_user(db, req)
    return user

@router.post("/login", response_model=TokenResponse, summary="Login for Access Token")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticates user with JSON email and password, returning a JWT bearer token.
    """
    user = authenticate_user(db, req)
    access_token = create_user_token(user)
    return TokenResponse(access_token=access_token, token_type="bearer")


class DemoLoginRequest(BaseModel):
    role: str  # "LENDER" or "ADMIN"


@router.post("/demo-login", response_model=TokenResponse, summary="Demo Institutional Login (Development Only)")
def demo_login(req: DemoLoginRequest, db: Session = Depends(get_db)):
    """
    Issues a token for a pre-seeded demo institutional account strictly when APP_ENV == 'development'.
    Avoids embedding credentials in frontend source code.
    """
    if settings.APP_ENV != "development":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not available outside development mode.")

    role_map = {
        "LENDER": "priya.lender@example.com",
        "ADMIN": "admin@credbridge.com",
    }
    email = role_map.get(req.role.upper())
    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported demo role.")

    user = get_user_by_email(db, email)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo account not seeded.")

    access_token = create_user_token(user)
    return TokenResponse(access_token=access_token, token_type="bearer")


class DigiLockerLoginRequest(BaseModel):
    session_id: Optional[str] = None
    masked_aadhaar: Optional[str] = None
    name: Optional[str] = "Ravi Kumar"
    is_new_user: Optional[bool] = False
    phone: Optional[str] = "+91 98765 43210"
    city: Optional[str] = "Bengaluru"
    occupation: Optional[str] = "Gig Delivery Partner"
    experience_months: Optional[int] = 18

class DigiLockerLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    is_new_user: bool
    mode: Optional[str] = "DEMO MODE"
    user: UserResponse


@router.get("/demo-users", summary="Get 10 Synthetic Demo Identities for DigiLocker Mock Mode")
def get_demo_users():
    """
    Returns the 10 synthetic demo identities for DEMO MODE DigiLocker authentication.
    Disabled outside development mode.
    """
    if settings.APP_ENV != "development":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not available outside development mode.")

    from app.scripts.seed_mock_data import DEMO_WORKERS
    return [
        {
            "index": w["index"],
            "name": w["name"],
            "masked_aadhaar": w["aadhaar"],
            "phone": w["phone"],
            "city": w["city"],
            "occupation": w["occupation"],
            "experience_months": w["experience_months"],
            "pattern": w["pattern"],
            "platforms": w["platforms"],
            "accounts_count": len(w["accounts"])
        }
        for w in DEMO_WORKERS
    ]

@router.get("/digilocker/session", summary="Initiate DigiLocker Authentication Session")
def get_digilocker_session():
    """
    Returns session initialization details for simulated DigiLocker DEMO MODE.
    """
    return identity_service.initiate_digilocker_auth()

@router.post("/digilocker", response_model=DigiLockerLoginResponse, summary="Authenticate Worker via DigiLocker")
@router.post("/digilocker-login", response_model=DigiLockerLoginResponse, summary="Authenticate Worker via DigiLocker")
def digilocker_login(req: DigiLockerLoginRequest, db: Session = Depends(get_db)):
    """
    Authenticates worker through DigiLocker identity verification (Demo Sandbox).
    If the worker exists, returns JWT token directly.
    If new user, provisions worker profile with verified Aadhaar metadata.
    """
    auth_result = identity_service.authenticate_or_register_worker(
        db=db,
        name=req.name,
        masked_aadhaar=req.masked_aadhaar,
        session_id=req.session_id,
        is_new_user=req.is_new_user or False,
        city=req.city,
        occupation=req.occupation,
        phone=req.phone
    )
    user = db.query(User).filter(User.id == auth_result["user"]["id"]).first()
    return DigiLockerLoginResponse(
        access_token=auth_result["access_token"],
        token_type=auth_result["token_type"],
        is_new_user=auth_result["is_new_user"],
        mode=auth_result.get("mode", "DEMO MODE"),
        user=user
    )

@router.get("/me", response_model=UserResponse, summary="Get Current User Profile")
def get_me(current_user: User = Depends(get_current_user)):
    """
    Protected endpoint returning current authenticated user profile and associated role profile.
    """
    return current_user
