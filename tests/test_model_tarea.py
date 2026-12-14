"""
Pruebas unitarias del modelo Tarea.
"""

from datetime import date

from models.tarea import db, Tarea


def test_crear_tarea(app_context):
    """
    Verifica la creación de una tarea.
    """

    tarea = Tarea(
        titulo="Actividad UNIR",
        descripcion="Prueba de modelo",
        prioridad="Alta",
        estado="Pendiente",
        fecha_vencimiento=date(2026, 12, 31)
    )

    db.session.add(tarea)
    db.session.commit()

    assert tarea.id is not None
    assert tarea.titulo == "Actividad UNIR"
    assert tarea.descripcion == "Prueba de modelo"


def test_prioridad_por_defecto(app_context):
    """
    Verifica el valor por defecto
    de prioridad.
    """

    tarea = Tarea(
        titulo="Validar prioridad"
    )

    db.session.add(tarea)
    db.session.commit()

    assert tarea.prioridad == "Media"


def test_estado_por_defecto(app_context):
    """
    Verifica el valor por defecto
    del estado.
    """

    tarea = Tarea(
        titulo="Validar estado"
    )

    db.session.add(tarea)
    db.session.commit()

    assert tarea.estado == "Pendiente"


def test_fecha_creacion_automatica(app_context):
    """
    Verifica que fecha_creacion
    sea generada automáticamente.
    """

    tarea = Tarea(
        titulo="Fecha"
    )

    db.session.add(tarea)
    db.session.commit()

    assert tarea.fecha_creacion is not None


def test_to_dict(app_context):
    """
    Verifica la conversión a JSON.
    """

    tarea = Tarea(
        titulo="Serializar",
        descripcion="Prueba JSON"
    )

    db.session.add(tarea)
    db.session.commit()

    resultado = tarea.to_dict()

    assert resultado["titulo"] == "Serializar"
    assert resultado["descripcion"] == "Prueba JSON"
    assert "fecha_creacion" in resultado


def test_repr(app_context):
    """
    Verifica la representación textual
    del objeto Tarea.
    """

    tarea = Tarea(
        titulo="Representacion"
    )

    db.session.add(tarea)
    db.session.commit()

    texto = repr(tarea)

    assert "Tarea" in texto
    assert "Representacion" in texto