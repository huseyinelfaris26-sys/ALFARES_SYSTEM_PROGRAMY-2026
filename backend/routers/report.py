from fastapi import APIRouter

router = APIRouter(prefix="/report", tags=["report"])


@router.get("/status")
def status():
    return {
        "service": "PDF Reports",
        "status": "ready",
    }


@router.get("/generate")
def generate():
    return {
        "message": "pdf generation connected",
    }
