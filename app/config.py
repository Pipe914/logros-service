"""Configuración del servicio leída desde variables de entorno.

En Kubernetes estas variables llegan desde el ConfigMap que genera el chart de Helm,
por eso cada entorno (dev, prod) puede tener valores distintos sin cambiar el código.
"""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Configuracion:
    entorno: str
    version: str
    mensaje_bienvenida: str
    nivel_log: str


def cargar_configuracion() -> Configuracion:
    """Lee la configuración del entorno con valores por defecto seguros para desarrollo local."""
    return Configuracion(
        entorno=os.getenv("APP_ENV", "local"),
        version=os.getenv("APP_VERSION", "dev"),
        mensaje_bienvenida=os.getenv("MENSAJE_BIENVENIDA", "Hola desde logros-service"),
        nivel_log=os.getenv("LOG_LEVEL", "info"),
    )
