"""Pruebas de la API HTTP. Requieren FastAPI y httpx (requirements-dev.txt)."""
import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

cliente = TestClient(app)


def test_health_y_ready():
    assert cliente.get("/health").json() == {"estado": "ok"}
    assert cliente.get("/ready").status_code == 200


def test_info_expone_configuracion():
    datos = cliente.get("/api/v1/info").json()
    assert datos["servicio"] == "logros-service"
    assert "entorno" in datos and "version" in datos


def test_progreso():
    datos = cliente.get("/api/v1/progreso", params={"puntos": 300}).json()
    assert datos["logros_alcanzados"] == ["Primera compra"]
    assert datos["siguiente_logro"] == "Cliente frecuente"
    assert datos["porcentaje_siguiente"] == 50


def test_crear_logro_y_duplicado():
    nuevo = {"codigo": "super_fan", "nombre": "Súper fan", "puntos_requeridos": 2000}
    assert cliente.post("/api/v1/logros", json=nuevo).status_code == 201
    assert cliente.post("/api/v1/logros", json=nuevo).status_code == 409


def test_puntos_negativos_rechazados():
    assert cliente.get("/api/v1/progreso", params={"puntos": -5}).status_code == 422
