import asyncio
from functools import lru_cache

import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry

from app.core.config import settings
from app.schemas.agriculture import (
    CurrentWeather,
    DailyForecast,
    WeatherRequest,
    WeatherResponse,
)


@lru_cache(maxsize=1)
def get_openmeteo_client() -> openmeteo_requests.Client:
    cache_session = requests_cache.CachedSession(
        str(settings.cache_dir / "weather_cache"),
        expire_after=1800,
    )
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    return openmeteo_requests.Client(session=retry_session)


def _fetch_weather_sync(payload: WeatherRequest) -> WeatherResponse:
    client = get_openmeteo_client()
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": payload.latitude,
        "longitude": payload.longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
        ],
        "timezone": payload.timezone,
        "forecast_days": payload.days,
    }

    responses = client.weather_api(url, params=params)
    response = responses[0]

    current = response.Current()
    daily = response.Daily()

    dates = pd.date_range(
        start=pd.to_datetime(daily.Time(), unit="s", utc=True),
        end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=daily.Interval()),
        inclusive="left",
    ).strftime("%Y-%m-%d").tolist()

    return WeatherResponse(
        coordinates={
            "latitude": round(float(response.Latitude()), 5),
            "longitude": round(float(response.Longitude()), 5),
            "elevation": round(float(response.Elevation()), 2),
        },
        current=CurrentWeather(
            temperature_2m=round(float(current.Variables(0).Value()), 2),
            relative_humidity_2m=round(float(current.Variables(1).Value()), 1),
            precipitation=round(float(current.Variables(2).Value()), 2),
            wind_speed_10m=round(float(current.Variables(3).Value()), 2),
        ),
        daily=DailyForecast(
            dates=dates,
            temperature_max=[round(float(v), 2) for v in daily.Variables(0).ValuesAsNumpy()],
            temperature_min=[round(float(v), 2) for v in daily.Variables(1).ValuesAsNumpy()],
            precipitation_sum=[round(float(v), 2) for v in daily.Variables(2).ValuesAsNumpy()],
            wind_speed_max=[round(float(v), 2) for v in daily.Variables(3).ValuesAsNumpy()],
        ),
    )


async def fetch_weather(payload: WeatherRequest) -> WeatherResponse:
    return await asyncio.to_thread(_fetch_weather_sync, payload)
