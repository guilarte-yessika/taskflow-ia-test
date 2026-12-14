"""
Archivo: tests/test_api_tasks.py

Proyecto: TaskFlow IA - Gestor Inteligente de Tareas

Objetivo:
Validar la integración entre los componentes:
- Flask (API REST).
- TareaService (lógica de negocio).
- SQLAlchemy (ORM).
- SQLite (persistencia).

Requisitos funcionales:
RF-01: Registrar tareas.
RF-02: Modificar tareas.
RF-03: Eliminar tareas.
RF-04: Consultar tareas.
RF-05: Cambiar estado.
RF-06: Filtrar por prioridad y estado.

Mejoras incorporadas:
- Escenarios positivos y negativos.
- Validación de códigos HTTP.
- Verificación de respuestas JSON.
- Filtros individuales y combinados.
- Persistencia de operaciones CRUD.
- Independencia entre casos de prueba.

Dependencia:
Utiliza los fixtures client y app definidos
en tests/conftest.py.
"""

from datetime import date

from models.tarea import db, Tarea


# =====================================================
# FUNCIONES AUXILIARES
# =====================================================

def crear_tarea_prueba(
    client,
    titulo="Tarea de integración",
    prioridad="Media"
):
    """
    Crea una tarea utilizando el endpoint POST.

    Permite reutilizar la creación de registros
    durante los diferentes casos de prueba.
    """

    response = client.post(
        "/api/tasks",
        json={
            "titulo": titulo,
            "descripcion": "Prueba automatizada",
            "prioridad": prioridad
        }
    )

    assert response.status_code == 201
    assert response.is_json

    data = response.get_json()

    assert data["id"] is not None

    return data["id"]


# =====================================================
# RF-04: CONSULTAR TAREAS
# =====================================================

def test_get_tareas_vacias(client):
    """
    PI-01:
    Verifica que la API devuelva una lista
    vacía cuando no existen tareas.
    """

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.is_json
    assert response.get_json() == []


def test_get_tareas_registradas(client):
    """
    PI-02:
    Verifica la recuperación de varias tareas.
    """

    crear_tarea_prueba(client, "Tarea 1")
    crear_tarea_prueba(client, "Tarea 2")

    response = client.get("/api/tasks")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 2

    titulos = [tarea["titulo"] for tarea in data]

    assert "Tarea 1" in titulos
    assert "Tarea 2" in titulos


def test_get_tarea_por_id(client):
    """
    PI-03:
    Verifica la consulta de una tarea existente.
    """

    id_tarea = crear_tarea_prueba(client)

    response = client.get(
        f"/api/tasks/{id_tarea}"
    )

    assert response.status_code == 200
    assert response.is_json

    data = response.get_json()

    assert data["id"] == id_tarea
    assert data["titulo"] == "Tarea de integración"


def test_get_tarea_inexistente(client):
    """
    PI-04:
    Verifica el manejo de una tarea inexistente.
    """

    response = client.get("/api/tasks/99999")

    assert response.status_code == 404

    data = response.get_json()

    assert data["error"] == "Tarea no encontrada"


# =====================================================
# RF-01: REGISTRAR TAREAS
# =====================================================

def test_post_tarea_valida(client):
    """
    PI-05:
    Verifica el registro de una tarea válida.

    Incluye la conversión de fecha implementada
    durante la corrección de incidencias.
    """

    payload = {
        "titulo": "Actividad UNIR",
        "descripcion": "Prueba de integración",
        "prioridad": "Alta",
        "fecha_vencimiento": "2026-12-31"
    }

    response = client.post(
        "/api/tasks",
        json=payload
    )

    assert response.status_code == 201
    assert response.is_json

    data = response.get_json()

    assert data["id"] is not None
    assert data["titulo"] == "Actividad UNIR"
    assert data["descripcion"] == "Prueba de integración"
    assert data["prioridad"] == "Alta"
    assert data["estado"] == "Pendiente"
    assert data["fecha_vencimiento"] == "2026-12-31"


def test_post_tarea_sin_titulo(client):
    """
    PI-06:
    Verifica que no se permita registrar
    una tarea sin título.
    """

    response = client.post(
        "/api/tasks",
        json={
            "descripcion": "Sin título",
            "prioridad": "Alta"
        }
    )

    assert response.status_code == 400
    assert response.is_json

    data = response.get_json()

    assert data["error"] == "El título es obligatorio"


def test_post_tarea_valores_defecto(client):
    """
    PI-07:
    Verifica la asignación automática
    de prioridad y estado.
    """

    response = client.post(
        "/api/tasks",
        json={
            "titulo": "Tarea básica"
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["prioridad"] == "Media"
    assert data["estado"] == "Pendiente"
    assert data["fecha_vencimiento"] is None


# =====================================================
# RF-02: MODIFICAR TAREAS
# =====================================================

def test_put_tarea(client):
    """
    PI-08:
    Verifica la modificación de una tarea.
    """

    id_tarea = crear_tarea_prueba(client)

    response = client.put(
        f"/api/tasks/{id_tarea}",
        json={
            "titulo": "Tarea actualizada",
            "descripcion": "Descripción modificada",
            "prioridad": "Alta",
            "fecha_vencimiento": "2026-12-31"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["titulo"] == "Tarea actualizada"
    assert data["descripcion"] == "Descripción modificada"
    assert data["prioridad"] == "Alta"
    assert data["fecha_vencimiento"] == "2026-12-31"

    # Confirmar que la actualización persiste.
    consulta = client.get(
        f"/api/tasks/{id_tarea}"
    )

    assert consulta.status_code == 200
    assert consulta.get_json()["titulo"] == "Tarea actualizada"


def test_put_tarea_inexistente(client):
    """
    PI-09:
    Verifica que modificar una tarea inexistente
    produzca una respuesta HTTP 404.
    """

    response = client.put(
        "/api/tasks/99999",
        json={
            "titulo": "No existe"
        }
    )

    assert response.status_code == 404


def test_put_eliminar_fecha_vencimiento(client):
    """
    PI-10:
    Verifica que pueda eliminarse una fecha
    de vencimiento mediante un valor null.
    """

    response = client.post(
        "/api/tasks",
        json={
            "titulo": "Tarea con fecha",
            "fecha_vencimiento": "2026-12-31"
        }
    )

    assert response.status_code == 201

    id_tarea = response.get_json()["id"]

    response = client.put(
        f"/api/tasks/{id_tarea}",
        json={
            "fecha_vencimiento": None
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["fecha_vencimiento"] is None


# =====================================================
# RF-05: CAMBIAR ESTADO
# =====================================================

def test_patch_estado_valido(client):
    """
    PI-11:
    Verifica la actualización del estado.
    """

    id_tarea = crear_tarea_prueba(client)

    response = client.patch(
        f"/api/tasks/{id_tarea}/estado",
        json={
            "estado": "Completada"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["estado"] == "Completada"


def test_patch_estado_invalido(client):
    """
    PI-12:
    Verifica que la API rechace
    estados no permitidos.
    """

    id_tarea = crear_tarea_prueba(client)

    response = client.patch(
        f"/api/tasks/{id_tarea}/estado",
        json={
            "estado": "Cancelada"
        }
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["error"] == "Estado inválido"


def test_patch_tarea_inexistente(client):
    """
    PI-13:
    Verifica el cambio de estado
    de una tarea inexistente.
    """

    response = client.patch(
        "/api/tasks/99999/estado",
        json={
            "estado": "Completada"
        }
    )

    assert response.status_code == 404


# =====================================================
# RF-06: FILTRAR TAREAS
# =====================================================

def test_filtrar_por_prioridad(client):
    """
    PI-14:
    Verifica el filtro por prioridad.
    """

    crear_tarea_prueba(
        client,
        titulo="Tarea Alta",
        prioridad="Alta"
    )

    crear_tarea_prueba(
        client,
        titulo="Tarea Baja",
        prioridad="Baja"
    )

    response = client.get(
        "/api/tasks?prioridad=Alta"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["prioridad"] == "Alta"
    assert data[0]["titulo"] == "Tarea Alta"


def test_filtrar_por_estado(client):
    """
    PI-15:
    Verifica el filtro por estado.
    """

    id_tarea = crear_tarea_prueba(
        client,
        titulo="Tarea completada"
    )

    crear_tarea_prueba(
        client,
        titulo="Tarea pendiente"
    )

    cambio = client.patch(
        f"/api/tasks/{id_tarea}/estado",
        json={
            "estado": "Completada"
        }
    )

    assert cambio.status_code == 200

    response = client.get(
        "/api/tasks?estado=Completada"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["estado"] == "Completada"


def test_filtrar_prioridad_y_estado(client):
    """
    PI-16:
    Verifica la combinación de filtros.
    """

    id_tarea = crear_tarea_prueba(
        client,
        titulo="Alta completada",
        prioridad="Alta"
    )

    crear_tarea_prueba(
        client,
        titulo="Alta pendiente",
        prioridad="Alta"
    )

    crear_tarea_prueba(
        client,
        titulo="Baja pendiente",
        prioridad="Baja"
    )

    cambio = client.patch(
        f"/api/tasks/{id_tarea}/estado",
        json={
            "estado": "Completada"
        }
    )

    assert cambio.status_code == 200

    response = client.get(
        "/api/tasks?prioridad=Alta&estado=Completada"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["titulo"] == "Alta completada"


# =====================================================
# RF-03: ELIMINAR TAREAS
# =====================================================

def test_delete_tarea(client):
    """
    PI-17:
    Verifica la eliminación de una tarea
    y confirma que no pueda consultarse.
    """

    id_tarea = crear_tarea_prueba(client)

    response = client.delete(
        f"/api/tasks/{id_tarea}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["mensaje"] == "Tarea eliminada"

    consulta = client.get(
        f"/api/tasks/{id_tarea}"
    )

    assert consulta.status_code == 404


# =====================================================
# PERSISTENCIA DE DATOS
# =====================================================

def test_persistencia_tarea(client, app):
    """
    PI-18:
    Verifica que una tarea creada mediante
    la API REST pueda recuperarse mediante
    una nueva sesión SQLAlchemy.

    Se utiliza SQLite en memoria.
    """

    id_tarea = crear_tarea_prueba(
        client,
        titulo="Persistencia SQLite"
    )

    with app.app_context():

        # Eliminar la sesión ORM actual.
        db.session.remove()

        # Consultar nuevamente el registro.
        tarea = db.session.get(
            Tarea,
            id_tarea
        )

        assert tarea is not None
        assert tarea.titulo == "Persistencia SQLite"