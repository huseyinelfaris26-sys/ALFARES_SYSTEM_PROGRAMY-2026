from fastapi import APIRouter

router = APIRouter(
    prefix="/soil"
)


@router.get("/status")
def status():

    return {

        "provider":
        "SoilGrids",

        "status":
        "ready"
    }


@router.get("/test")
def soil_test():

    return {

        "ph": 7.2,

        "nitrogen": 70,

        "phosphorus": 40,

        "potassium": 55
    }
