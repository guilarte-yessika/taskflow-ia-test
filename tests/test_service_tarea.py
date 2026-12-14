"""
Archivo: tests/test_service_tarea.py

Pruebas de la capa TareaService.

INC-04:
Se amplía la cobertura funcional para incluir:
- Fechas válidas e inválidas.
- CRUD.
- Filtros individuales y combinados.
- Persistencia de cambios.
- Registros inexistentes.
"""

from datetime import date

import pytest
from werkzeug.exceptions import NotFound

from models.tarea import db, Tarea
from services.tarea_service import TareaService


# =====================================================
# CONVERSIÓN DE FECHAS
# =====================================================

def test_convertir_fecha():

    resultado = TareaService.convertir_fecha(
        "2026-12-31"
    )

    assert resultado == date(2026, 12, 31)


def test_convertir_fecha_none():

    assert TareaService.convertir_fecha(None) is None


def test_convertir_fecha_vacia():

    assert TareaService.convertir_fecha("") is None


@pytest.mark.parametrize(
    "fecha",
    [
        "31-12-2026",
        "2026-13-01",
        "fecha-invalida"
    ]
)
def test_convertir_fecha_invalida(fecha):
    """
    INC-04:
    Verifica que una fecha inválida
    genere una excepción controlable.
    """

    with pytest.raises(ValueError):
        TareaService.convertir_fecha(fecha)


# =====================================================
# CREACIÓN Y PERSISTENCIA
# =====================================================

def test_crear_tarea(app_context):

    tarea = TareaService.crear({
        "titulo": "Nueva tarea",
        "descripcion": "Prueba",
        "prioridad": "Alta",
        "fecha_vencimiento": "2026-12-31"
    })

    assert tarea.id is not None
    assert tarea.titulo == "Nueva tarea"
    assert tarea.prioridad == "Alta"
    assert tarea.estado == "Pendiente"
    assert tarea.fecha_vencimiento == date(2026, 12, 31)

    # Verificar persistencia real en SQLite.
    db.session.expire_all()

    registro = db.session.get(Tarea, tarea.id)

    assert registro is not None
    assert registro.titulo == "Nueva tarea"


def test_crear_tarea_valores_por_defecto(app_context):

    tarea = TareaService.crear({
        "titulo": "Valores por defecto"
    })

    assert tarea.prioridad == "Media"
    assert tarea.estado == "Pendiente"
    assert tarea.fecha_vencimiento is None


# =====================================================
# CONSULTAS
# =====================================================

def test_obtener_todas(app_context):

    TareaService.crear({
        "titulo": "Consulta"
    })

    tareas = TareaService.obtener_todas()

    assert len(tareas) == 1


def test_obtener_por_id(app_context):

    tarea = TareaService.crear({
        "titulo": "Buscar"
    })

    resultado = TareaService.obtener_por_id(tarea.id)

    assert resultado.id == tarea.id


def test_obtener_por_id_inexistente(app_context):

    resultado = TareaService.obtener_por_id(99999)

    assert resultado is None


# =====================================================
# FILTROS
# =====================================================

def test_filtrar_por_prioridad(app_context):

    TareaService.crear({
        "titulo": "Alta",
        "prioridad": "Alta"
    })

    TareaService.crear({
        "titulo": "Baja",
        "prioridad": "Baja"
    })

    resultados = TareaService.obtener_todas(
        prioridad="Alta"
    )

    assert len(resultados) == 1
    assert resultados[0].prioridad == "Alta"


def test_filtrar_por_estado(app_context):

    tarea = TareaService.crear({
        "titulo": "Finalizada"
    })

    TareaService.cambiar_estado(
        tarea.id,
        "Completada"
    )

    TareaService.crear({
        "titulo": "Pendiente"
    })

    resultados = TareaService.obtener_todas(
        estado="Completada"
    )

    assert len(resultados) == 1
    assert resultados[0].estado == "Completada"


def test_filtrar_prioridad_y_estado(app_context):
    """
    INC-04:
    Valida filtros combinados.
    """

    tarea = TareaService.crear({
        "titulo": "Alta completada",
        "prioridad": "Alta"
    })

    TareaService.cambiar_estado(
        tarea.id,
        "Completada"
    )

    TareaService.crear({
        "titulo": "Alta pendiente",
        "prioridad": "Alta"
    })

    resultados = TareaService.obtener_todas(
        prioridad="Alta",
        estado="Completada"
    )

    assert len(resultados) == 1
    assert resultados[0].titulo == "Alta completada"


# =====================================================
# ACTUALIZACIÓN
# =====================================================

def test_actualizar_tarea(app_context):

    tarea = TareaService.crear({
        "titulo": "Original"
    })

    actualizada = TareaService.actualizar(
        tarea.id,
        {
            "titulo": "Actualizada",
            "prioridad": "Alta"
        }
    )

    assert actualizada.titulo == "Actualizada"
    assert actualizada.prioridad == "Alta"


def test_actualizar_fecha_vencimiento(app_context):

    tarea = TareaService.crear({
        "titulo": "Fecha"
    })

    actualizada = TareaService.actualizar(
        tarea.id,
        {
            "fecha_vencimiento": "2026-12-31"
        }
    )

    assert actualizada.fecha_vencimiento == date(
        2026, 12, 31
    )


def test_eliminar_fecha_vencimiento(app_context):
    """
    INC-04:
    Verifica que una fecha pueda
    eliminarse enviando null.
    """

    tarea = TareaService.crear({
        "titulo": "Fecha opcional",
        "fecha_vencimiento": "2026-12-31"
    })

    actualizada = TareaService.actualizar(
        tarea.id,
        {
            "fecha_vencimiento": None
        }
    )

    assert actualizada.fecha_vencimiento is None


def test_actualizar_tarea_inexistente(app_context):

    with pytest.raises(NotFound):
        TareaService.actualizar(
            99999,
            {"titulo": "No existe"}
        )


# =====================================================
# CAMBIO DE ESTADO
# =====================================================

def test_cambiar_estado(app_context):

    tarea = TareaService.crear({
        "titulo": "Estado"
    })

    actualizada = TareaService.cambiar_estado(
        tarea.id,
        "Completada"
    )

    assert actualizada.estado == "Completada"


def test_cambiar_estado_inexistente(app_context):

    with pytest.raises(NotFound):
        TareaService.cambiar_estado(
            99999,
            "Completada"
        )


# =====================================================
# ELIMINACIÓN
# =====================================================

def test_eliminar_tarea(app_context):

    tarea = TareaService.crear({
        "titulo": "Eliminar"
    })

    id_tarea = tarea.id

    resultado = TareaService.eliminar(id_tarea)

    assert resultado is True

    registro = db.session.get(Tarea, id_tarea)

    assert registro is None


def test_eliminar_tarea_inexistente(app_context):

    with pytest.raises(NotFound):
        TareaService.eliminar(99999)