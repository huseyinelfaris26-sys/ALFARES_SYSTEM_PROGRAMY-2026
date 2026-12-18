from fastapi import APIRouter
from services.weather_service import get_weather
from services.visualcrossing_service import get_current_weather

router = APIRouter(prefix="/weather")


@router.get("/")
def weather_open_meteo():
    return get_weather()


@router.get("/status")
def weather_status():
    return {"service": "Open-Meteo", "status": "online"}


@router.get("/current")
def weather_current(city: str = "Deir ez-Zor"):
    return get_current_weather(city)
