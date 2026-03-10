from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.auth import AuthResponse, ForgotPasswordRequest, GoogleLoginRequest, LoginRequest, RefreshRequest, RegisterRequest, ResetPasswordRequest
from app.schemas.common import MessageResponse
from app.schemas.user import UserOut
from app.services.auth_service import AuthService
from app.services.password_reset_service import PasswordResetService

router = APIRouter()


@router.post('/register', response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    access, refresh, user = AuthService(db).register(payload.email, payload.password, payload.name)
    return {'ok': True, 'accessToken': access, 'refreshToken': refresh, 'user': user}


@router.post('/login', response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    access, refresh, user = AuthService(db).login(payload.email, payload.password)
    return {'ok': True, 'accessToken': access, 'refreshToken': refresh, 'user': user}


@router.post('/google', response_model=AuthResponse)
def login_google(payload: GoogleLoginRequest, db: Session = Depends(get_db)):
    access, refresh, user = AuthService(db).login_with_google(payload.resolved_token())
    return {'ok': True, 'accessToken': access, 'refreshToken': refresh, 'user': user}


@router.post('/refresh')
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    access, refresh_token = AuthService(db).refresh(payload.refresh_token)
    return {'ok': True, 'accessToken': access, 'refreshToken': refresh_token}


@router.post('/logout', response_model=MessageResponse)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    AuthService(db).logout(payload.refresh_token)
    return {'ok': True, 'message': 'Logged out'}


@router.post('/forgot-password', response_model=MessageResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    PasswordResetService(db).request(payload.email)
    return {'ok': True, 'message': 'If the account exists, a reset code has been issued'}


@router.post('/reset-password', response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    PasswordResetService(db).reset(payload.email, payload.code, payload.new_password)
    return {'ok': True, 'message': 'Password updated'}


@router.get('/me', response_model=UserOut)
def me(current_user = Depends(get_current_user)):
    return current_user
