from fastapi import APIRouter

from app.core.db import ping_db

router = APIRouter()


@router.get('')
def health_root():
    return {'ok': True, 'service': 'web-watch-api'}


@router.get('/db')
def health_db():
    return {'ok': ping_db(), 'service': 'database'}
