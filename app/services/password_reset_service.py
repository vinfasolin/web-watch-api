from datetime import datetime, timedelta, timezone
import logging
import secrets

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.security import get_password_hash
from app.integrations.email_client import EmailClient
from app.models.password_reset import PasswordReset
from app.repositories.password_reset_repository import PasswordResetRepository
from app.repositories.user_repository import UserRepository
from app.utils.hashing import sha256_text
from app.utils.ids import generate_id

settings = get_settings()
logger = logging.getLogger(__name__)


class PasswordResetService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.password_resets = PasswordResetRepository(db)
        self.email_client = EmailClient()

    def request(self, email: str) -> None:
        user = self.users.get_by_email(email)
        if not user or not user.password_hash:
            return
        code = f'{secrets.randbelow(999999):06d}'
        model = PasswordReset(
            id=generate_id(),
            user_id=user.id,
            code_hash=sha256_text(code),
            expires_at=(datetime.now(timezone.utc) + timedelta(minutes=settings.password_reset_expire_minutes)).isoformat(),
            is_used=False,
        )
        self.password_resets.create(model)
        try:
            self.email_client.send_password_reset(user.email, code)
        except Exception:
            logger.exception('Password reset email failed for user %s', user.id)
            raise AppException(502, 'EMAIL_DELIVERY_FAILED', 'Failed to send password reset email')

    def reset(self, email: str, code: str, new_password: str) -> None:
        user = self.users.get_by_email(email)
        if not user:
            raise AppException(400, 'INVALID_RESET_CODE', 'Invalid reset request')
        latest = self.password_resets.get_latest_for_user(user.id)
        if not latest or latest.is_used or latest.code_hash != sha256_text(code):
            raise AppException(400, 'INVALID_RESET_CODE', 'Invalid reset code')
        if datetime.fromisoformat(latest.expires_at) < datetime.now(timezone.utc):
            raise AppException(400, 'RESET_CODE_EXPIRED', 'Reset code expired')
        user.password_hash = get_password_hash(new_password)
        latest.is_used = True
        self.db.add(user)
        self.db.add(latest)
        self.db.commit()
