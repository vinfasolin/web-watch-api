from app.integrations.google_oauth import verify_google_id_token


class GoogleAuthService:
    def verify(self, token: str) -> dict:
        return verify_google_id_token(token)
