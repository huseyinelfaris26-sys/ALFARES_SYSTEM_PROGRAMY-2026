import os
import requests

API_KEY = os.getenv(
    "VISUAL_CROSSING_API_KEY"
)

BASE_URL = (
    "https://weather.visualcrossing.com"
    "/VisualCrossingWebServices"
    "/rest/services/timeline"
)


def get_current_weather(
    location
):

    response = requests.get(

        f"{BASE_URL}/{location}",

        params={

            "key":
            API_KEY,

            "unitGroup":
            "metric",

            "include":
            "current"
        },

        timeout=30
    )

    return response.json()
