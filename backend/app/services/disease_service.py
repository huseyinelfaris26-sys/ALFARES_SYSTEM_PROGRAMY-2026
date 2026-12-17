import io
import asyncio
from pathlib import Path

import numpy as np
from PIL import Image

from app.core.config import settings
from app.db.database import DISEASE_CATALOG
from app.schemas.agriculture import DiseaseScanResponse

try:
    import onnxruntime as ort
except ImportError:  # pragma: no cover
    ort = None

_session_cache: dict[str, object] = {}


def _get_onnx_session(model_path: Path):
    if ort is None or not model_path.exists():
        return None
    key = str(model_path)
    if key not in _session_cache:
        _session_cache[key] = ort.InferenceSession(
            key,
            providers=["CPUExecutionProvider"],
        )
    return _session_cache[key]


def _preprocess_image(image_bytes: bytes, size: int = 224) -> np.ndarray:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize((size, size))
    arr = np.asarray(image, dtype=np.float32) / 255.0
    arr = np.transpose(arr, (2, 0, 1))  # CHW
    return np.expand_dims(arr, axis=0)  # NCHW


def _diagnose_sync(image_bytes: bytes) -> DiseaseScanResponse:
    session = _get_onnx_session(settings.model_path)

    if session is None:
        # وضع احتياطي ذكي عند عدم توفر ملف ONNX: تحليل متوسط اللون كمؤشر مبدئي
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((64, 64))
        arr = np.asarray(img, dtype=np.float32)
        green_ratio = float(np.mean((arr[:, :, 1] > arr[:, :, 0]) & (arr[:, :, 1] > 60)))
        disease_key = "healthy" if green_ratio > 0.45 else "late_blight"
        confidence = round(max(green_ratio, 1 - green_ratio), 3)
    else:
        tensor = _preprocess_image(image_bytes)
        input_name = session.get_inputs()[0].name
        outputs = session.run(None, {input_name: tensor})
        logits = outputs[0][0]
        probs = np.exp(logits - np.max(logits))
        probs /= probs.sum()
        idx = int(np.argmax(probs))
        class_names = list(DISEASE_CATALOG.keys())
        disease_key = class_names[min(idx, len(class_names) - 1)]
        confidence = round(float(probs[idx]), 3)

    info = DISEASE_CATALOG[disease_key]
    return DiseaseScanResponse(
        crop=info["crop"],
        disease_name_ar=info["name_ar"],
        disease_name_en=info["name_en"],
        confidence=confidence,
        severity=info["severity"],
        treatment_ar=info["treatment"],
        prevention_ar=info["prevention"],
    )


async def diagnose_crop_image(image_bytes: bytes) -> DiseaseScanResponse:
    return await asyncio.to_thread(_diagnose_sync, image_bytes)
