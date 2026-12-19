import os
import shutil
import uuid

from fastapi import (
    APIRouter,
    UploadFile,
    File
)

router = APIRouter(
    prefix="/disease"
)

UPLOAD_FOLDER = "uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


@router.get("/status")
def status():

    return {

        "service":
        "Plant Disease Detection",

        "status":
        "ready"
    }


@router.post("/predict")
async def predict(
    image: UploadFile = File(...)
):

    file_name = (
        f"{uuid.uuid4()}.jpg"
    )

    path = os.path.join(
        UPLOAD_FOLDER,
        file_name
    )

    with open(
        path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            image.file,
            buffer
        )

    return {

        "uploaded": True,

        "file": file_name,

        "prediction":
        "pending_ai_integration"
    }
