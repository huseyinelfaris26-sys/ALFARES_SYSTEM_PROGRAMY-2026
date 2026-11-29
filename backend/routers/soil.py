from fastapi import APIRouter

router = APIRouter()

@router.get("/soil/info")
def soil():

    return {
        "provider": "SoilGrids",
        "status": "ready"
    }
