from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

from jose import JWTError, jwt

from app.core.config import get_settings
from app.core.exceptions import AppException

settings = get_settings()
ALGORITHM = 'HS256'


def _encode_token(data: dict[str, Any], expires_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    to_encode = data.copy()
    to_encode.update({'exp': now + expires_delta, 'iat': now, 'jti': str(uuid4())})
    return jwt.encode(to_encode, settings.secret_key, algorithm=ALGORITHM)


def create_access_token(subject: str) -> str:
    return _encode_token({'sub': subject, 'type': 'access'}, timedelta(minutes=settings.access_token_expire_minutes))


def create_refresh_token(subject: str, token_id: str) -> str:
    return _encode_token({'sub': subject, 'type': 'refresh', 'token_id': token_id}, timedelta(days=settings.refresh_token_expire_days))


def decode_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise AppException(401, 'INVALID_TOKEN', 'Invalid or expired token') from exc
