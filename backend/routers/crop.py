from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class CropInput(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float

@router.post("/crop/recommend")
def recommend_crop(data: CropInput):

    if data.nitrogen > 80:
        crop = "Wheat"
    elif data.rainfall > 150:
        crop = "Rice"
    else:
        crop = "Barley"

    return {
        "recommended_crop": crop
    }
