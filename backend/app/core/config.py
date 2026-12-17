from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ALFARES Smart Agriculture System API"
    app_version: str = "2.0.0-2026"
    debug: bool = Field(default=False)
    api_v1_prefix: str = "/api/v1"

    # Paths
    base_dir: Path = Path(__file__).resolve().parents[2]
    db_path: Path = base_dir / "data" / "alfares_agri.db"
    model_path: Path = base_dir / "models" / "crop_disease.onnx"
    font_path: Path = base_dir / "assets" / "fonts" / "Amiri-Regular.ttf"
    cache_dir: Path = base_dir / ".cache"

    # MQTT IoT
    mqtt_broker: str = "broker.hivemq.com"
    mqtt_port: int = 1883
    mqtt_topic_prefix: str = "alfares/farm"

    # CORS
    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
settings.db_path.parent.mkdir(parents=True, exist_ok=True)
settings.cache_dir.mkdir(parents=True, exist_ok=True)
