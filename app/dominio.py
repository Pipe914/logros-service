"""Reglas de negocio del servicio: logros y cálculo de progreso.

Este módulo no depende de FastAPI ni de ninguna librería externa,
así se puede probar de forma aislada.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Logro:
    codigo: str
    nombre: str
    puntos_requeridos: int


@dataclass(frozen=True)
class Progreso:
    puntos: int
    logros_alcanzados: List[Logro]
    siguiente_logro: Optional[Logro]
    porcentaje_siguiente: int  # avance hacia el siguiente logro (0-100)


# Logros iniciales del catálogo (datos de ejemplo para la demostración).
LOGROS_INICIALES = [
    Logro("PRIMERA_COMPRA", "Primera compra", 100),
    Logro("CLIENTE_FRECUENTE", "Cliente frecuente", 500),
    Logro("EMBAJADOR", "Embajador de la marca", 1000),
    #Logro("LEYENDA", "Leyenda del programa", 2000),
]


@dataclass
class RepositorioLogros:
    """Almacén en memoria. Suficiente para la demo: el servicio no guarda estado persistente."""

    _logros: Dict[str, Logro] = field(default_factory=dict)

    @classmethod
    def con_datos_iniciales(cls) -> "RepositorioLogros":
        repo = cls()
        for logro in LOGROS_INICIALES:
            repo.agregar(logro)
        return repo

    def listar(self) -> List[Logro]:
        """Devuelve los logros ordenados por puntos requeridos."""
        return sorted(self._logros.values(), key=lambda l: l.puntos_requeridos)

    def agregar(self, logro: Logro) -> Logro:
        if logro.codigo in self._logros:
            raise ValueError(f"Ya existe un logro con código {logro.codigo}")
        if logro.puntos_requeridos <= 0:
            raise ValueError("Los puntos requeridos deben ser mayores que cero")
        self._logros[logro.codigo] = logro
        return logro


def calcular_progreso(puntos: int, logros: List[Logro]) -> Progreso:
    """Calcula qué logros tiene el usuario y cuánto le falta para el siguiente."""
    if puntos < 0:
        raise ValueError("Los puntos no pueden ser negativos")
    ordenados = sorted(logros, key=lambda l: l.puntos_requeridos)
    alcanzados = [l for l in ordenados if puntos >= l.puntos_requeridos]
    pendientes = [l for l in ordenados if puntos < l.puntos_requeridos]
    siguiente = pendientes[0] if pendientes else None

    if siguiente is None:
        porcentaje = 100
    else:
        base = alcanzados[-1].puntos_requeridos if alcanzados else 0
        tramo = siguiente.puntos_requeridos - base
        porcentaje = int((puntos - base) * 100 / tramo)

    return Progreso(puntos, alcanzados, siguiente, porcentaje)
