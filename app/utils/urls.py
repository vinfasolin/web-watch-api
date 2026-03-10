from urllib.parse import urlparse

def normalize_url(url: str) -> str:
    return url.strip()

def get_domain(url: str) -> str:
    return urlparse(url).netloc
