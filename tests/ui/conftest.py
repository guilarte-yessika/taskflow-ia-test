"""Fixtures E2E de TaskFlow IA.

Se crea una instancia Flask independiente de app.py para configurar SQLite
antes de inicializar SQLAlchemy. Nunca utiliza instance/taskflow.db.
"""

from pathlib import Path
from threading import Thread

import pytest
from flask import Flask, render_template
from werkzeug.serving import make_server

from models.tarea import db
from routes.tarea_routes import tarea_bp


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="function")
def ui_server(tmp_path):
    """Arranca Flask en un puerto libre con una BD SQLite temporal por test."""
    application = Flask(
        "taskflow_ui_tests",
        template_folder=str(PROJECT_ROOT / "templates"),
        static_folder=str(PROJECT_ROOT / "static"),
    )
    database_file = tmp_path / "taskflow_ui_test.db"
    application.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{database_file.as_posix()}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    db.init_app(application)
    application.register_blueprint(tarea_bp)

    @application.get("/")
    def index():
        return render_template("index.html")

    with application.app_context():
        db.create_all()

    server = make_server("127.0.0.1", 0, application, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()
        with application.app_context():
            db.session.remove()
            db.drop_all()


@pytest.fixture
def taskflow_page(page, ui_server):
    """Abre la interfaz y espera la primera consulta GET a la API."""
    with page.expect_response(
        lambda response: response.request.method == "GET"
        and "/api/tasks" in response.url
    ):
        page.goto(ui_server)
    return page
