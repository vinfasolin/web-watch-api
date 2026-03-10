from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.filters import normalize_search
from app.core.pagination import normalize_take
from app.core.tokens import decode_token
from app.repositories.user_repository import UserRepository


def get_pagination_params(take: int | None = None, limit: int | None = None, cursor: str | None = None, q: str | None = None, search: str | None = None):
    return {'take': normalize_take(take, limit), 'cursor': cursor, 'q': normalize_search(q, search)}


def get_current_user(authorization: str = Header(default=''), db: Session = Depends(get_db)):
    if not authorization.startswith('Bearer '):
        raise HTTPException(status_code=401, detail='Missing bearer token')
    token = authorization.split(' ', 1)[1]
    payload = decode_token(token)
    if payload.get('type') != 'access':
        raise HTTPException(status_code=401, detail='Invalid access token')
    user = UserRepository(db).get_by_id(payload['sub'])
    if not user:
        raise HTTPException(status_code=401, detail='User not found')
    return user
