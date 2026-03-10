from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.common import MessageResponse
from app.schemas.user import UserEmailUpdateRequest, UserOut, UserPasswordUpdateRequest, UserUpdateRequest
from app.services.user_service import UserService

router = APIRouter()


@router.get('/me', response_model=UserOut)
def get_me(current_user=Depends(get_current_user)):
    return current_user


@router.patch('/me', response_model=UserOut)
def update_me(payload: UserUpdateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return UserService(db).update_profile(current_user, payload.name, payload.picture)


@router.patch('/me/email', response_model=UserOut)
def update_email(payload: UserEmailUpdateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return UserService(db).update_email(current_user, payload.email)


@router.patch('/me/password', response_model=UserOut)
def update_password(payload: UserPasswordUpdateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return UserService(db).update_password(current_user, payload.current_password, payload.new_password)


@router.delete('/me', response_model=MessageResponse)
def delete_account(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    UserService(db).delete_account(current_user)
    return {'ok': True, 'message': 'Account deleted'}
