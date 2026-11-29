from fastapi import APIRouter

router = APIRouter(
    prefix="/satellite"
)

@router.get("/ndvi")
def ndvi_info():

    return {

        "formula":
        "(NIR-RED)/(NIR+RED)",

        "description":
        "Normalized Difference Vegetation Index"
    }


@router.get("/health")
def health():

    return {

        "service":
        "Sentinel-2",

        "status":
        "ready"
    }
