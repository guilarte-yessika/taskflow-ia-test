"""
Archivo: services/tarea_service.py

Proyecto: TaskFlow IA

INC-02:
Actualización de métodos obsoletos de SQLAlchemy.

INC-04:
Conservación y validación del tratamiento de fechas.

Se mantiene la interfaz pública del servicio para
garantizar compatibilidad con routes/tarea_routes.py.
"""

from datetime import datetime

from models.tarea import db, Tarea


class TareaService:

    @staticmethod
    def convertir_fecha(fecha_str):
        """
        Convierte una fecha en formato YYYY-MM-DD
        al tipo date requerido por SQLAlchemy.

        INC-04:
        Se mantiene la corrección aplicada
        durante la Actividad 1.

        Si la fecha es inválida, se genera
        ValueError para que pueda ser gestionado
        por la capa HTTP.
        """

        if not fecha_str:
            return None

        return datetime.strptime(
            fecha_str,
            "%Y-%m-%d"
        ).date()

    @staticmethod
    def obtener_todas(prioridad=None, estado=None):
        """
        Obtiene tareas aplicando filtros opcionales.

        Permite:
        - Consultar todas las tareas.
        - Filtrar por prioridad.
        - Filtrar por estado.
        - Combinar ambos filtros.
        """

        query = db.select(Tarea)

        if prioridad:
            query = query.filter_by(
                prioridad=prioridad
            )

        if estado:
            query = query.filter_by(
                estado=estado
            )

        return db.session.execute(
            query
        ).scalars().all()

    @staticmethod
    def obtener_por_id(id_tarea):
        """
        INC-02:
        Sustituye Query.get() por Session.get().
        """

        return db.session.get(
            Tarea,
            id_tarea
        )

    @staticmethod
    def crear(data):
        """
        Registra una nueva tarea.

        Convierte la fecha antes de persistirla
        para evitar errores de tipo SQLite Date.
        """

        fecha_vencimiento = (
            TareaService.convertir_fecha(
                data.get("fecha_vencimiento")
            )
        )

        tarea = Tarea(
            titulo=data["titulo"],
            descripcion=data.get("descripcion"),
            prioridad=data.get(
                "prioridad",
                "Media"
            ),
            estado="Pendiente",
            fecha_vencimiento=fecha_vencimiento
        )

        db.session.add(tarea)
        db.session.commit()

        return tarea

    @staticmethod
    def actualizar(id_tarea, data):
        """
        Actualiza una tarea existente.

        INC-02:
        Utiliza db.get_or_404().

        INC-04:
        Convierte fecha_vencimiento cuando
        está presente en la solicitud.
        """

        tarea = db.get_or_404(
            Tarea,
            id_tarea
        )

        tarea.titulo = data.get(
            "titulo",
            tarea.titulo
        )

        tarea.descripcion = data.get(
            "descripcion",
            tarea.descripcion
        )

        tarea.prioridad = data.get(
            "prioridad",
            tarea.prioridad
        )

        if "fecha_vencimiento" in data:

            tarea.fecha_vencimiento = (
                TareaService.convertir_fecha(
                    data["fecha_vencimiento"]
                )
            )

        db.session.commit()

        return tarea

    @staticmethod
    def cambiar_estado(id_tarea, estado):
        """
        Modifica el estado de una tarea.

        INC-02:
        Se utiliza db.get_or_404() para
        recuperar el registro.
        """

        tarea = db.get_or_404(
            Tarea,
            id_tarea
        )

        tarea.estado = estado

        db.session.commit()

        return tarea

    @staticmethod
    def eliminar(id_tarea):
        """
        Elimina físicamente una tarea.

        INC-02:
        Se utiliza db.get_or_404().
        """

        tarea = db.get_or_404(
            Tarea,
            id_tarea
        )

        db.session.delete(tarea)
        db.session.commit()

        return True