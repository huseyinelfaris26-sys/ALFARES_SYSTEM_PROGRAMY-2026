import os
import base64
import requests

PLANT_ID_API_KEY = os.getenv(
    "PLANT_ID_API_KEY"
)

PLANT_ID_URL = (
    "https://plant.id/api/v3/health_assessment"
)


def image_to_base64(
    image_path: str
):

    with open(
        image_path,
        "rb"
    ) as image_file:

        return base64.b64encode(
            image_file.read()
        ).decode("utf-8")


def analyze_plant(
    image_path: str
):

    try:

        image_base64 = image_to_base64(
            image_path
        )

        headers = {

            "Api-Key":
            PLANT_ID_API_KEY,

            "Content-Type":
            "application/json"
        }

        payload = {

            "images": [
                image_base64
            ]
        }

        response = requests.post(
            PLANT_ID_URL,
            headers=headers,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        return response.json()

    except Exception as e:

        return {

            "success": False,

            "error": str(e)
        }
