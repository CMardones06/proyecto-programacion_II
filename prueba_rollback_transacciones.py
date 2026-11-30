from datetime import datetime, timedelta
from sqlalchemy import create_engine, event
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, Session

from persistencia.database import Base
from persistencia.models import Estadia, Pago, Suscripcion
import persistencia.repository as modulo_repository
from persistencia.repository import EstacionamientoRepository


def provocar_fallo_antes_de_guardar_pago(session, flush_context, instances):
    if any(isinstance(obj, Pago) for obj in session.new):
        raise SQLAlchemyError("Fallo inducido para verificar rollback.")


def main():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    SessionPrueba = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
    )
    modulo_repository.SessionLocal = SessionPrueba
    repo = EstacionamientoRepository()

    try:
        patente = "ROLL01"
        repo.registrar_vehiculo(patente, "Prueba rollback", "900000001")
        ingreso = datetime(2026, 11, 30, 9, 0, 0)
        repo.registrar_estadia(patente, "por_minuto", ingreso)

        salida = ingreso + timedelta(minutes=2)
        estadia_logica = type(
            "EstadiaLogicaPrueba",
            (),
            {
                "activa": False,
                "patente": patente,
                "fecha_salida": salida,
            },
        )()
        pago_logico = type(
            "PagoLogicoPrueba",
            (),
            {
                "monto": 60,
                "modalidad": "por_minuto",
                "fecha_registro": salida,
                "concepto": "Prueba de rollback",
            },
        )()

        event.listen(Session, "before_flush", provocar_fallo_antes_de_guardar_pago)
        try:
            repo.registrar_salida(
                patente,
                {
                    "estadia": estadia_logica,
                    "monto": 60,
                    "pago": pago_logico,
                },
            )
            raise AssertionError("Se esperaba un fallo inducido al guardar el pago.")
        except SQLAlchemyError as error:
            print("Fallo de salida inducido:", error)
        finally:
            event.remove(Session, "before_flush", provocar_fallo_antes_de_guardar_pago)

        estadia_db = (
            repo.session.query(Estadia)
            .filter(Estadia.vehiculo_id == 1)
            .one()
        )
        pagos_salida = repo.session.query(Pago).all()

        assert estadia_db.activa is True
        assert estadia_db.fecha_salida is None
        assert estadia_db.monto_pagado is None
        assert pagos_salida == []
        print("OK: la estadía sigue activa y no existe pago parcial.")

        event.listen(Session, "before_flush", provocar_fallo_antes_de_guardar_pago)
        try:
            repo.registrar_suscripcion(
                patente,
                datetime(2026, 11, 30, 12, 0, 0),
                85000,
            )
            raise AssertionError("Se esperaba un fallo inducido al guardar el pago mensual.")
        except SQLAlchemyError as error:
            print("Fallo de suscripción inducido:", error)
        finally:
            event.remove(Session, "before_flush", provocar_fallo_antes_de_guardar_pago)

        suscripciones = repo.session.query(Suscripcion).count()
        pagos = repo.session.query(Pago).count()
        assert suscripciones == 0
        assert pagos == 0
        print("OK: no existe suscripción ni pago parcial.")

        print("\nTODAS LAS PRUEBAS DE ROLLBACK FUERON EXITOSAS.")

    finally:
        repo.cerrar()
        engine.dispose()


if __name__ == "__main__":
    main()
