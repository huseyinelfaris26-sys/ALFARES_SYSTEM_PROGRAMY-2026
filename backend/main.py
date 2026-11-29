from fastapi import FastAPI

from routers.weather import router as weather_router
from routers.disease import router as disease_router
from routers.eppo import router as eppo_router
from routers.satellite import router as satellite_router
from routers.crop import router as crop_router
from routers.soil import router as soil_router

app = FastAPI(
    title="ALFARES AI API",
    version="2026"
)

app.include_router(weather_router, tags=["Weather"])
app.include_router(disease_router, tags=["Disease"])
app.include_router(eppo_router, tags=["EPPO"])
app.include_router(satellite_router, tags=["Satellite"])
app.include_router(crop_router, tags=["Crop"])
app.include_router(soil_router, tags=["Soil"])

@app.get("/")
def root():
    return {
        "project": "ALFARES_SYSTEM_PROGRAMY-2026",
        "status": "online"
    }
