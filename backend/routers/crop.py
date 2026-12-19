from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(
    prefix="/crop"
)


class CropInput(
    BaseModel
):

    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float


@router.post("/recommend")
def recommend(
    data: CropInput
):

    if data.rainfall > 180:

        crop = "Rice"

    elif data.temperature > 25:

        crop = "Corn"

    else:

        crop = "Wheat"

    return {

        "recommended_crop":
        crop
    }


@router.get("/status")
def status():

    return {

        "service":
        "Crop Recommendation",

        "status":
        "online"
    }
