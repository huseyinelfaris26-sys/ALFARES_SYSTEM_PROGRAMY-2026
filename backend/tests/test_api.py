import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_area_calculator():
    r = client.post("/api/v1/calculators/area", json={
        "length_m": 100, "width_m": 50,
        "plant_spacing_cm": 30, "row_spacing_cm": 70,
    })
    assert r.status_code == 200
    data = r.json()
    assert data["area_m2"] == 5000.0
    assert data["area_donums"] == 5.0
    assert data["estimated_plants"] > 0


def test_agri_calculator():
    r = client.post("/api/v1/calculators/agri", json={
        "area_donums": 10, "crop_type": "wheat",
    })
    assert r.status_code == 200
    assert r.json()["seeds_kg"] == 120.0


def test_qr_generate():
    r = client.post("/api/v1/qr/generate", json={"content": "https://example.com"})
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert len(r.content) > 100


def test_iot_telemetry_roundtrip():
    r = client.post("/api/v1/iot/telemetry", json={
        "device_id": "sensor-001", "temperature": 25.5,
        "soil_moisture": 62.0, "humidity": 70.0,
    })
    assert r.status_code == 200
    assert r.json()["status"] == "stored"
