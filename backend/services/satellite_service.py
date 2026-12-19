import requests

CATALOG_URL = (
    "https://sh.dataspace.copernicus.eu/catalog/v1/search"
)

def search_images():

    payload = {

        "collections": [
            "sentinel-2-l2a"
        ],

        "limit": 5
    }

    response = requests.post(
        CATALOG_URL,
        json=payload,
        timeout=30
    )

    return response.json()
