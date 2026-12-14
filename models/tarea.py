"""
Archivo: models/tarea.py

Modelo de datos de TaskFlow IA.

INC-02:
Se sustituye datetime.utcnow() por una función
compatible con las recomendaciones actuales
de Python para trabajar con fechas UTC.

La representación almacenada continúa siendo
UTC sin zona horaria, para conservar la
compatibilidad con la base SQLite existente.
"""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


def obtener_fecha_utc():
    """
    Genera la fecha actual en UTC.

    Se utiliza datetime.now(timezone.utc)
    y se elimina la información de zona horaria
    para mantener el formato del modelo existente.
    """

    return datetime.now(timezone.utc).replace(
        tzinfo=None
    )


class Tarea(db.Model):

    __tablename__ = "tareas"

    # Identificador único.
    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    # Título obligatorio.
    titulo = db.Column(
        db.String(150),
        nullable=False
    )

    # Descripción opcional.
    descripcion = db.Column(
        db.Text,
        nullable=True
    )

    # Prioridad por defecto.
    prioridad = db.Column(
        db.String(20),
        nullable=False,
        default="Media"
    )

    # Estado inicial.
    estado = db.Column(
        db.String(20),
        nullable=False,
        default="Pendiente"
    )

    # INC-02: Fecha UTC sin utilizar utcnow().
    fecha_creacion = db.Column(
        db.DateTime,
        nullable=False,
        default=obtener_fecha_utc
    )

    # Fecha de vencimiento opcional.
    fecha_vencimiento = db.Column(
        db.Date,
        nullable=True
    )

    def to_dict(self):
        """
        Convierte la entidad en un diccionario
        compatible con respuestas JSON.
        """

        return {
            "id": self.id,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "prioridad": self.prioridad,
            "estado": self.estado,
            "fecha_creacion": (
                self.fecha_creacion.isoformat()
                if self.fecha_creacion else None
            ),
            "fecha_vencimiento": (
                self.fecha_vencimiento.isoformat()
                if self.fecha_vencimiento else None
            )
        }

    def __repr__(self):
        """
        Representación textual para depuración.
        """

        return (
            f"<Tarea id={self.id}, "
            f"titulo='{self.titulo}', "
            f"estado='{self.estado}'>"
        )