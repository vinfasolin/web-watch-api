from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.security import get_password_hash, verify_password
from app.core.tokens import create_access_token, create_refresh_token, decode_token
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.services.google_auth_service import GoogleAuthService
from app.utils.hashing import sha256_text
from app.utils.ids import generate_id

settings = get_settings()


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.refresh_tokens = RefreshTokenRepository(db)
        self.google_auth = GoogleAuthService()

    def _issue_tokens(self, user: User):
        refresh_id = generate_id()
        refresh_plain = create_refresh_token(user.id, refresh_id)
        refresh_model = RefreshToken(
            id=refresh_id,
            user_id=user.id,
            token_hash=sha256_text(refresh_plain),
            expires_at=(datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)).isoformat(),
            is_revoked=False,
        )
        self.refresh_tokens.create(refresh_model)
        access_token = create_access_token(user.id)
        return access_token, refresh_plain

    def register(self, email: str, password: str, name: str | None = None):
        normalized_email = email.lower().strip()
        if self.users.get_by_email(normalized_email):
            raise AppException(409, 'EMAIL_ALREADY_EXISTS', 'Email already registered')
        user = User(id=generate_id(), email=normalized_email, name=name, password_hash=get_password_hash(password), is_active=True)
        self.users.save(user)
        return (*self._issue_tokens(user), user)

    def login(self, email: str, password: str):
        user = self.users.get_by_email(email.lower().strip())
        if not user or not user.password_hash or not verify_password(password, user.password_hash):
            raise AppException(401, 'INVALID_CREDENTIALS', 'Invalid email or password')
        return (*self._issue_tokens(user), user)

    def login_with_google(self, google_token: str):
        payload = self.google_auth.verify(google_token)
        email = str(payload.get('email', '')).lower().strip()
        sub = payload.get('sub')
        if not email or not sub:
            raise AppException(400, 'INVALID_GOOGLE_TOKEN', 'Google token missing email or sub')
        user = self.users.get_by_google_sub(sub) or self.users.get_by_email(email)
        if not user:
            user = User(id=generate_id(), email=email, name=payload.get('name'), picture=payload.get('picture'), google_sub=sub, is_active=True)
        else:
            user.google_sub = sub
            user.name = payload.get('name') or user.name
            user.picture = payload.get('picture') or user.picture
        self.users.save(user)
        return (*self._issue_tokens(user), user)

    def refresh(self, refresh_token: str):
        payload = decode_token(refresh_token)
        if payload.get('type') != 'refresh':
            raise AppException(401, 'INVALID_REFRESH_TOKEN', 'Invalid refresh token')
        model = self.refresh_tokens.get_by_hash(sha256_text(refresh_token))
        if not model or model.is_revoked:
            raise AppException(401, 'REFRESH_TOKEN_REVOKED', 'Refresh token revoked')
        if datetime.fromisoformat(model.expires_at) < datetime.now(timezone.utc):
            raise AppException(401, 'REFRESH_TOKEN_EXPIRED', 'Refresh token expired')
        user = self.users.get_by_id(payload['sub'])
        if not user:
            raise AppException(404, 'USER_NOT_FOUND', 'User not found')
        model.is_revoked = True
        self.refresh_tokens.save(model)
        access_token, new_refresh = self._issue_tokens(user)
        return access_token, new_refresh

    def logout(self, refresh_token: str):
        model = self.refresh_tokens.get_by_hash(sha256_text(refresh_token))
        if model:
            model.is_revoked = True
            self.refresh_tokens.save(model)
        return True
