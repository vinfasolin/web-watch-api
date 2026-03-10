from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.user import UserOut


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class GoogleLoginRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id_token: str | None = Field(default=None, alias="idToken")
    credential: str | None = None
    token: str | None = None

    def resolved_token(self) -> str:
        return self.id_token or self.credential or self.token or ""


class RefreshRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    refresh_token: str = Field(alias="refreshToken")


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    email: EmailStr
    code: str
    new_password: str = Field(alias="newPassword")


class AuthResponse(BaseModel):
    ok: bool = True
    accessToken: str
    refreshToken: str
    user: UserOut