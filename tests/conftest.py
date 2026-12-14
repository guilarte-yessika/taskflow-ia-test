"""
Archivo: tests/conftest.py

Proyecto: TaskFlow IA

INC-01: Aislamiento de la base de datos de pruebas.

Se crea una aplicación Flask independiente para
cada prueba, utilizando SQLite en memoria.

Objetivo:
- Evitar modificaciones en la base de datos productiva.
- Garantizar independencia entre pruebas.
- Reutilizar los modelos y rutas existentes.
"""

import pytest

from flask import Flask

from models.tarea import db
from routes.tarea_routes import tarea_bp


@pytest.fixture
def app():
    """
    Crea una aplicación Flask exclusiva para pruebas.

    La configuración se establece ANTES de inicializar
    SQLAlchemy, corrigiendo la incidencia INC-01.
    """

    test_app = Flask(__name__)

    test_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )

    # Inicializar ORM con la aplicación de pruebas.
    db.init_app(test_app)

    # Registrar los endpoints REST existentes.
    test_app.register_blueprint(tarea_bp)

    with test_app.app_context():

        # Crear estructura de tablas temporal.
        db.create_all()

        yield test_app

        # Eliminar datos y cerrar la sesión.
        db.session.remove()
        db.drop_all()


@pytest.fixture
def app_context(app):
    """
    Proporciona un contexto Flask activo
    para las pruebas del modelo y servicios.
    """

    with app.app_context():
        yield


@pytest.fixture
def client(app):
    """
    Cliente HTTP para las pruebas de integración.

    Permite ejecutar solicitudes REST sin iniciar
    un servidor Flask externo.
    """

    return app.test_client()