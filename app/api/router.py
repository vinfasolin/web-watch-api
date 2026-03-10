from fastapi import APIRouter

from app.api.v1.alerts import router as alerts_router
from app.api.v1.auth import router as auth_router
from app.api.v1.health import router as health_router
from app.api.v1.scraping import router as scraping_router
from app.api.v1.source_items import router as source_items_router
from app.api.v1.source_runs import router as source_runs_router
from app.api.v1.sources import router as sources_router
from app.api.v1.users import router as users_router

api_router = APIRouter()
api_router.include_router(health_router, prefix='/health', tags=['health'])
api_router.include_router(auth_router, prefix='/auth', tags=['auth'])
api_router.include_router(users_router, prefix='/users', tags=['users'])
api_router.include_router(sources_router, prefix='/sources', tags=['sources'])
api_router.include_router(source_runs_router, prefix='/source-runs', tags=['source-runs'])
api_router.include_router(source_items_router, prefix='/source-items', tags=['source-items'])
api_router.include_router(alerts_router, prefix='/alerts', tags=['alerts'])
api_router.include_router(scraping_router, prefix='/scraping', tags=['scraping'])
