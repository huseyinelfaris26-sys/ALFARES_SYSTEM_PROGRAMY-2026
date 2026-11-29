from fastapi import APIRouter

from services.weather_service import (
    get_weather
)

router = APIRouter(
    prefix="/weather"
)

@router.get("/")
def current_weather():

    return get_weather()


@router.get("/status")
def weather_status():

    return {
        "service": "Open-Meteo",
        "status": "online"
    }

from services.visualcrossing_service import (
    get_current_weather
)

@router.get(
    "/current"
)
def current_weather():

    return get_current_weather(
        "Deir ez-Zor"
    )
