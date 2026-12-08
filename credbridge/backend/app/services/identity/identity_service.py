import os
import uuid
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.enums import UserRole
from app.models.worker_profile import WorkerProfile
from app.providers.digilocker.mock_digilocker_provider import MockDigiLockerProvider
from app.providers.digilocker.digilocker_provider import BaseDigiLockerProvider
from app.services.auth_service import create_user_token

class IdentityService:
    """
    Simulated DigiLocker Identity Provider Service (DEMO MODE only).
    Real DigiLocker OAuth2 integration is not implemented yet; configuring
    DIGILOCKER_MODE=production fails fast rather than silently falling back to mock.
    """

    def __init__(self):
        self.mode = os.getenv("DIGILOCKER_MODE", "mock").lower()
        if self.mode == "production":
            raise RuntimeError(
                "DIGILOCKER_MODE=production is not supported: live DigiLocker OAuth2 integration is not implemented."
            )
        self.provider: BaseDigiLockerProvider = MockDigiLockerProvider()

    def is_demo_mode(self) -> bool:
        return True

    def initiate_digilocker_auth(self, redirect_url: Optional[str] = None) -> Dict[str, Any]:
        """
        Starts a simulated DigiLocker session in DEMO MODE.
        """
        sess = self.provider.initiate_verification(worker_id="pending", redirect_url=redirect_url)
        sess["mode"] = "DEMO MODE"
        return sess

    def authenticate_or_register_worker(
        self,
        db: Session,
        name: Optional[str] = None,
        masked_aadhaar: Optional[str] = None,
        session_id: Optional[str] = None,
        is_new_user: bool = False,
        city: Optional[str] = None,
        occupation: Optional[str] = None,
        phone: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Resolves or provisions a worker user atomically from DigiLocker Demo Sandbox identity.
        Never requires or stores passwords, OTPs, or username credentials.
        """
        verified_name = name or "Ravi Kumar"
        uid_mask = masked_aadhaar

        user: Optional[User] = None
        is_new = False

        if not is_new_user:
            clean_email = f"{verified_name.lower().replace(' ', '.')}@demo.credbridge.local"
            filters = [
                (User.name == verified_name),
                (User.email == clean_email),
                (User.email == "ravi.worker@example.com")
            ]
            if uid_mask:
                filters.append(User.identity_provider_user_id == uid_mask)
            from sqlalchemy import or_
            user = db.query(User).filter(or_(*filters)).first()

        if not user:
            # Auto-provision minimal worker profile
            is_new = True
            new_id = uuid.uuid4().hex[:8]
            user = User(
                name=verified_name,
                identity_provider="DigiLocker Sandbox",
                identity_provider_user_id=uid_mask,
                email=f"worker.{new_id}@digilocker.demo.credbridge.local",
                password_hash=None,
                role=UserRole.WORKER,
                is_active=True,
                is_demo=True
            )
            db.add(user)
            db.flush()

            worker_prof = WorkerProfile(
                user_id=user.id,
                phone=phone or "+91 98765 43210",
                city=city or "Bengaluru",
                occupation=occupation or "Gig Delivery Partner",
                experience_months=18,
                profile_completion=100.0,
                identity_status="VERIFIED",
                identity_source="DigiLocker",
                identity_verified_at=datetime.now(timezone.utc),
                masked_aadhaar=uid_mask,
                identity_name=verified_name
            )
            db.add(worker_prof)
            db.commit()
            db.refresh(user)
        else:
            # Ensure identity attributes are up to date
            user.identity_provider = "DigiLocker"
            user.identity_provider_user_id = uid_mask
            if user.worker_profile:
                user.worker_profile.identity_status = "VERIFIED"
                user.worker_profile.identity_source = "DigiLocker"
                user.worker_profile.masked_aadhaar = uid_mask
                user.worker_profile.identity_name = verified_name
            db.commit()

        token = create_user_token(user)

        return {
            "access_token": token,
            "token_type": "bearer",
            "is_new_user": is_new,
            "mode": "DEMO MODE" if self.is_demo_mode() else "PRODUCTION",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role.value if hasattr(user.role, "value") else str(user.role),
                "is_active": user.is_active,
                "worker_profile": {
                    "identity_status": "VERIFIED",
                    "identity_source": "DigiLocker",
                    "masked_aadhaar": uid_mask,
                    "identity_name": verified_name
                }
            }
        }

# Global singleton
identity_service = IdentityService()
