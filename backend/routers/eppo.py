from fastapi import APIRouter

from services.eppo_service import (
    search_name
)

router = APIRouter(
    prefix="/eppo"
)

@router.get("/search")
def search_pest(
    name: str
):

    return search_name(name)


@router.get("/status")
def status():

    return {
        "service": "EPPO",
        "status": "online"
    }
