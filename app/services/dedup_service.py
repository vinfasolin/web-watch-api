from app.utils.hashing import sha256_text


class DedupService:
    def build_key(self, title: str, url: str) -> str:
        return sha256_text(f'{title}|{url}')
