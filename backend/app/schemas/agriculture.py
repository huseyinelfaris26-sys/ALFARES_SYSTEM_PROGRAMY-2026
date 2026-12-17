from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class FarmLocation(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="خط العرض")
    longitude: float = Field(..., ge=-180, le=180, description="خط الطول")


class WeatherRequest(FarmLocation):
    days: int = Field(default=7, ge=1, le=16, description="عدد أيام التوقع")
    timezone: str = Field(default="auto", description="المنطقة الزمنية")


class CurrentWeather(BaseModel):
    temperature_2m: float
    relative_humidity_2m: float
    precipitation: float = 0.0
    wind_speed_10m: float = 0.0


class DailyForecast(BaseModel):
    dates: list[str]
    temperature_max: list[float]
    temperature_min: list[float]
    precipitation_sum: list[float]
    wind_speed_max: list[float]


class WeatherResponse(BaseModel):
    coordinates: dict[str, float]
    current: CurrentWeather
    daily: DailyForecast


class AreaCalculatorRequest(BaseModel):
    length_m: float = Field(..., gt=0, description="الطول بالأمتار")
    width_m: float = Field(..., gt=0, description="العرض بالأمتار")
    shape: Literal["rectangle", "circle", "triangle"] = "rectangle"
    plant_spacing_cm: float = Field(default=30.0, gt=0, description="المسافة بين النباتات سم")
    row_spacing_cm: float = Field(default=70.0, gt=0, description="المسافة بين الصفوف سم")


class AreaCalculatorResponse(BaseModel):
    area_m2: float
    area_hectares: float
    area_donums: float
    estimated_plants: int
    water_requirement_liters_per_irrigation: float


class AgriCalculatorRequest(BaseModel):
    area_donums: float = Field(..., gt=0, description="المساحة بالدونم")
    crop_type: str = Field(default="wheat", description="نوع المحصول")
    irrigation_cycles_per_week: int = Field(default=3, ge=1, le=14)


class AgriCalculatorResponse(BaseModel):
    crop_type: str
    seeds_kg: float
    fertilizer_npk_kg: dict[str, float]
    weekly_water_m3: float
    notes_ar: str


class DiseaseScanResponse(BaseModel):
    crop: str
    disease_name_ar: str
    disease_name_en: str
    confidence: float
    severity: Literal["low", "medium", "high"]
    treatment_ar: list[str]
    prevention_ar: list[str]


class QRGenerateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=1024)
    label: str = Field(default="حقل زراعي", max_length=100)
    fill_color: tuple[int, int, int] = (27, 94, 32)
    back_color: tuple[int, int, int] = (255, 255, 255)


class IoTTelemetryIn(BaseModel):
    device_id: str = Field(..., min_length=2, max_length=64)
    temperature: float | None = None
    soil_moisture: float | None = Field(default=None, ge=0, le=100)
    humidity: float | None = Field(default=None, ge=0, le=100)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class IoTTelemetryOut(IoTTelemetryIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
