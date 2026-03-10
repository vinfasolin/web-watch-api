from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401
from app.api.router import api_router
from app.core.config import get_settings
from app.core.db import ping_db
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.scheduler import scheduler
from app.jobs.scheduler_registry import register_jobs

settings = get_settings()
configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    register_jobs()
    try:
        yield
    finally:
        if scheduler.running:
            scheduler.shutdown(wait=False)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url='/docs',
    openapi_url='/openapi.json',
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

register_exception_handlers(app)
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get('/')
def root():
    return {'ok': True, 'name': settings.app_name, 'version': settings.app_version, 'env': settings.app_env}


@app.get('/health')
def health():
    return {'ok': True, 'service': settings.app_name, 'version': settings.app_version}


@app.get('/db')
def db_health():
    return {'ok': ping_db()}
