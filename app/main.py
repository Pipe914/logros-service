"""API HTTP del microservicio (capa delgada sobre el dominio).

Endpoints:
- GET  /health                       -> liveness probe de Kubernetes
- GET  /ready                        -> readiness probe de Kubernetes
- GET  /api/v1/info                  -> entorno, versión y mensaje (muestra la config de Helm)
- GET  /api/v1/logros                -> catálogo de logros
- POST /api/v1/logros                -> agrega un logro (en memoria)
- GET  /api/v1/progreso?puntos=350   -> progreso de un usuario según sus puntos
"""
import logging

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from app.config import cargar_configuracion
from app.dominio import Logro, RepositorioLogros, calcular_progreso

config = cargar_configuracion()
logging.basicConfig(level=config.nivel_log.upper())
log = logging.getLogger("logros-service")

app = FastAPI(title="logros-service", version=config.version)
repositorio = RepositorioLogros.con_datos_iniciales()


class LogroEntrada(BaseModel):
    codigo: str = Field(min_length=3, max_length=40)
    nombre: str = Field(min_length=3, max_length=80)
    puntos_requeridos: int = Field(gt=0)


@app.get("/health")
def health() -> dict:
    """El proceso está vivo."""
    return {"estado": "ok"}


@app.get("/ready")
def ready() -> dict:
    """El servicio está listo para recibir tráfico."""
    return {"estado": "listo"}


@app.get("/api/v1/info")
def info() -> dict:
    """Permite verificar qué configuración aplicó Helm en cada entorno."""
    return {
        "servicio": "logros-service",
        "entorno": config.entorno,
        "version": config.version,
        "mensaje": config.mensaje_bienvenida,
    }


@app.get("/api/v1/logros")
def listar_logros() -> list:
    return [l.__dict__ for l in repositorio.listar()]


@app.post("/api/v1/logros", status_code=201)
def crear_logro(entrada: LogroEntrada) -> dict:
    try:
        logro = repositorio.agregar(Logro(entrada.codigo.upper(), entrada.nombre, entrada.puntos_requeridos))
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    log.info("Logro creado: %s", logro.codigo)
    return logro.__dict__


@app.get("/api/v1/progreso")
def progreso(puntos: int = Query(ge=0, description="Puntos acumulados del usuario")) -> dict:
    resultado = calcular_progreso(puntos, repositorio.listar())
    return {
        "puntos": resultado.puntos,
        "logros_alcanzados": [l.nombre for l in resultado.logros_alcanzados],
        "siguiente_logro": resultado.siguiente_logro.nombre if resultado.siguiente_logro else None,
        "porcentaje_siguiente": resultado.porcentaje_siguiente,
    }
