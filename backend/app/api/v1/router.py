from fastapi import APIRouter, File, UploadFile
from fastapi.responses import Response

from app.db.database import DISEASE_CATALOG, get_connection
from app.schemas.agriculture import (
    AgriCalculatorRequest,
    AgriCalculatorResponse,
    AreaCalculatorRequest,
    AreaCalculatorResponse,
    DiseaseScanResponse,
    IoTTelemetryIn,
    QRGenerateRequest,
    WeatherRequest,
    WeatherResponse,
)
from app.services.disease_service import diagnose_crop_image
from app.services.mqtt_service import mqtt_manager
from app.services.pdf_service import build_farm_report_pdf
from app.services.qr_service import generate_qr_png
from app.services.weather_service import fetch_weather

router = APIRouter()


@router.get("/health", tags=["النظام"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "system": "ALFARES Smart Agriculture 2026"}


@router.post("/weather", response_model=WeatherResponse, tags=["الطقس"])
async def weather_endpoint(payload: WeatherRequest) -> WeatherResponse:
    return await fetch_weather(payload)


@router.post("/calculators/area", response_model=AreaCalculatorResponse, tags=["الحاسبات"])
async def calculate_area(payload: AreaCalculatorRequest) -> AreaCalculatorResponse:
    if payload.shape == "circle":
        radius = payload.length_m / 2
        area = 3.14159265 * radius * radius
    elif payload.shape == "triangle":
        area = 0.5 * payload.length_m * payload.width_m
    else:
        area = payload.length_m * payload.width_m

    area_hectares = area / 10_000
    area_donums = area / 1_000  # الدونم = 1000 م²
    plant_spacing_m = payload.plant_spacing_cm / 100
    row_spacing_m = payload.row_spacing_cm / 100
    estimated_plants = max(1, int(area / (plant_spacing_m * row_spacing_m)))

    return AreaCalculatorResponse(
        area_m2=round(area, 2),
        area_hectares=round(area_hectares, 4),
        area_donums=round(area_donums, 4),
        estimated_plants=estimated_plants,
        water_requirement_liters_per_irrigation=round(area * 4.5, 1),
    )


@router.post("/calculators/agri", response_model=AgriCalculatorResponse, tags=["الحاسبات"])
async def calculate_agriculture(payload: AgriCalculatorRequest) -> AgriCalculatorResponse:
    rates = {
        "wheat": {"seeds": 12.0, "n": 8.0, "p": 5.0, "k": 4.0, "water": 35.0},
        "corn": {"seeds": 10.0, "n": 12.0, "p": 6.0, "k": 6.0, "water": 50.0},
        "tomato": {"seeds": 0.3, "n": 15.0, "p": 10.0, "k": 12.0, "water": 45.0},
    }
    r = rates.get(payload.crop_type.lower(), rates["wheat"])
    return AgriCalculatorResponse(
        crop_type=payload.crop_type,
        seeds_kg=round(payload.area_donums * r["seeds"], 2),
        fertilizer_npk_kg={
            "N": round(payload.area_donums * r["n"], 2),
            "P": round(payload.area_donums * r["p"], 2),
            "K": round(payload.area_donums * r["k"], 2),
        },
        weekly_water_m3=round(payload.area_donums * r["water"], 1),
        notes_ar="الكميات تقديرية وتعدل حسب تحليل التربة ومرحلة النمو.",
    )


@router.post("/disease/scan", response_model=DiseaseScanResponse, tags=["التشخيص بالكاميرا"])
async def scan_crop_disease(file: UploadFile = File(...)) -> DiseaseScanResponse:
    image_bytes = await file.read()
    return await diagnose_crop_image(image_bytes)


@router.get("/disease/catalog", tags=["التشخيص بالكاميرا"])
async def disease_catalog() -> dict:
    return DISEASE_CATALOG


@router.post("/qr/generate", tags=["QR"])
async def generate_qr(payload: QRGenerateRequest) -> Response:
    png_bytes = generate_qr_png(payload)
    return Response(content=png_bytes, media_type="image/png")


@router.post("/reports/pdf", tags=["تقارير PDF"])
async def generate_pdf_report(
    farm_name: str,
    crop: str,
    area_donums: float,
    weather_summary: str,
) -> Response:
    pdf_bytes = build_farm_report_pdf(
        farm_name=farm_name,
        crop=crop,
        area_donums=area_donums,
        weather_summary=weather_summary,
        recommendations=[
            "الري في الصباح الباكر لتقليل الفاقد بالتبخر.",
            "فحص أوراق النباتات أسبوعياً بالكاميرا.",
            "ضبط برنامج التسميد حسب مرحلة النمو.",
        ],
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline; filename=alfares_report.pdf"},
    )


@router.post("/iot/telemetry", tags=["إنترنت الأشياء MQTT"])
async def receive_telemetry(payload: IoTTelemetryIn) -> dict:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO telemetry (device_id, temperature, soil_moisture, humidity, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload.device_id,
                payload.temperature,
                payload.soil_moisture,
                payload.humidity,
                payload.timestamp.isoformat(),
            ),
        )
        record_id = cur.lastrowid

    mqtt_manager.publish_telemetry(payload.device_id, payload.model_dump(mode="json"))
    return {"status": "stored", "id": record_id}
