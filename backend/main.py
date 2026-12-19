from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import router as api_v1_router
from app.core.config import settings
from app.db.database import init_db
from app.services.mqtt_service import mqtt_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    mqtt_manager.start()
    yield
    mqtt_manager.stop()


app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_origins,
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)
app.include_router(api_v1_router, prefix=settings.api_v1_prefix)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "ALFARES Smart Agriculture System 2026", "docs": "/docs"}
