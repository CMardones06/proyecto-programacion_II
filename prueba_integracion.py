from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from persistencia.database import Base
from persistencia import models
import persistencia.repository as modulo_repository
from persistencia.models import Vehiculo, Estadia, Pago
from persistencia.repository import EstacionamientoRepository
from logica_p.logica import GestorEstacionamiento

engine_prueba = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False}
)

Base.metadata.create_all(bind=engine_prueba)

SessionPrueba = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine_prueba
)

modulo_repository.SessionLocal = SessionPrueba

repo = EstacionamientoRepository()
gestor = GestorEstacionamiento()

try:
    patente = "TURBO01"
    ingreso = datetime(2026, 11, 30, 12, 0)
    salida = ingreso + timedelta(seconds=70)

    gestor.registrar_vehiculo(
        patente, "Prueba Turbo", "123456789"
    )
    repo.registrar_vehiculo(
        patente, "Prueba Turbo", "123456789"
    )

    estadia_logica = gestor.registrar_ingreso(
        patente, "por_minuto", ingreso
    )

    estadia_bd = repo.registrar_estadia(
        patente, estadia_logica.modalidad.nombre,
        estadia_logica.fecha_ingreso
    )

    resultado = gestor.registrar_salida(patente, salida)

    estadia_guardada, pago_guardado = repo.registrar_salida(
        patente, resultado
    )

    estadia_consultada = (
        repo.session.query(Estadia)
        .filter(Estadia.id == estadia_bd.id)
        .first()
    )

    pago_consultado = (
        repo.session.query(Pago)
        .filter(Pago.estadia_id == estadia_bd.id)
        .first()
    )

    print("\n--- RESULTADO DE INTEGRACIÓN ---")
    print("Vehículo:", repo.buscar_vehiculo_por_patente(patente).patente)
    print("Estadía activa:", estadia_consultada.activa)
    print("Fecha de salida:", estadia_consultada.fecha_salida)
    print("Monto pagado:", estadia_consultada.monto_pagado)
    print("Pago registrado:", pago_consultado is not None)
    print("Monto del pago:", pago_consultado.monto)
    print("Concepto:", pago_consultado.concepto)

    assert estadia_consultada.activa is False
    assert estadia_consultada.monto_pagado == 60
    assert pago_consultado is not None
    assert pago_consultado.monto == 60

    print("\n¡TODAS LAS COMPROBACIONES FUERON EXITOSAS!")

finally:
    repo.cerrar()
    engine_prueba.dispose()