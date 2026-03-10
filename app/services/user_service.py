from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import get_password_hash, verify_password
from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)

    def update_profile(self, user, name: str | None = None, picture: str | None = None):
        if name is not None:
            user.name = name
        if picture is not None:
            user.picture = picture
        return self.users.save(user)

    def update_email(self, user, email: str):
        if user.google_sub and not user.password_hash:
            raise AppException(400, 'GOOGLE_ACCOUNT_EMAIL_LOCKED', 'Google-only accounts cannot change email here')
        existing = self.users.get_by_email(email)
        if existing and existing.id != user.id:
            raise AppException(409, 'EMAIL_ALREADY_EXISTS', 'Email already in use')
        user.email = email.lower()
        return self.users.save(user)

    def update_password(self, user, current_password: str, new_password: str):
        if not user.password_hash:
            raise AppException(400, 'GOOGLE_ACCOUNT_PASSWORD_LOCKED', 'Google-only accounts cannot change local password')
        if not verify_password(current_password, user.password_hash):
            raise AppException(401, 'INVALID_PASSWORD', 'Current password is invalid')
        user.password_hash = get_password_hash(new_password)
        return self.users.save(user)

    def delete_account(self, user):
        self.users.delete(user)
