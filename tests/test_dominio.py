"""Pruebas de las reglas de negocio (no requieren FastAPI)."""
import pytest

from app.dominio import Logro, RepositorioLogros, calcular_progreso


def test_sin_puntos_no_tiene_logros():
    repo = RepositorioLogros.con_datos_iniciales()
    p = calcular_progreso(0, repo.listar())
    assert p.logros_alcanzados == []
    assert p.siguiente_logro.codigo == "PRIMERA_COMPRA"
    assert p.porcentaje_siguiente == 0


def test_progreso_intermedio():
    repo = RepositorioLogros.con_datos_iniciales()
    p = calcular_progreso(300, repo.listar())  # entre 100 y 500
    assert [l.codigo for l in p.logros_alcanzados] == ["PRIMERA_COMPRA"]
    assert p.siguiente_logro.codigo == "CLIENTE_FRECUENTE"
    assert p.porcentaje_siguiente == 50


def test_todos_los_logros_alcanzados():
    repo = RepositorioLogros.con_datos_iniciales()
    p = calcular_progreso(5000, repo.listar())
    assert p.siguiente_logro is None
    assert p.porcentaje_siguiente == 100


def test_no_permite_puntos_negativos():
    with pytest.raises(ValueError):
        calcular_progreso(-1, [])


def test_no_permite_logro_duplicado():
    repo = RepositorioLogros.con_datos_iniciales()
    with pytest.raises(ValueError):
        repo.agregar(Logro("EMBAJADOR", "Repetido", 10))
