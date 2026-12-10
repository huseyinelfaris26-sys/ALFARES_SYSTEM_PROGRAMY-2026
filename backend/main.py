from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from routers.weather import router as weather_router
from routers.disease import router as disease_router
from routers.eppo import router as eppo_router
from routers.satellite import router as satellite_router
from routers.crop import router as crop_router
from routers.soil import router as soil_router
from routers.report import router as report_router

app = FastAPI(
    title="ALFARES SMART AGRICULTURE API",
    description="نظام الفارس للزراعة الذكية - ALFARES_SYSTEM_PROGRAMY-2026",
    version="1.1.0",
    contact={
        "name": "ALFARES Team",
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Serve generated reports and uploads if needed
if os.path.exists("generated_reports"):
    app.mount("/reports_files", StaticFiles(directory="generated_reports"), name="reports_files")

app.include_router(weather_router, tags=["Weather"])
app.include_router(disease_router, tags=["Disease Detection"])
app.include_router(eppo_router, tags=["EPPO"])
app.include_router(satellite_router, tags=["Satellite"])
app.include_router(crop_router, tags=["Crop Recommendation"])
app.include_router(soil_router, tags=["Soil"])
app.include_router(report_router, tags=["Reports"])


@app.get("/")
def root():
    return {
        "project": "ALFARES_SYSTEM_PROGRAMY-2026",
        "name": "ALFARES SMART AGRICULTURE",
        "name_ar": "نظام الفارس للزراعة الذكية",
        "status": "online",
        "version": "1.1.0",
        "modules": [
            "weather",
            "crop",
            "disease",
            "eppo",
            "satellite",
            "soil",
            "report"
        ],
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "version": "1.1.0"
    }
