from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from persistencia.database import Base
from persistencia import models
import persistencia.repository as modulo_repository
from persistencia.repository import EstacionamientoRepository
from logica_p.logica import GestorEstacionamiento


engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False}
)

Base.metadata.create_all(bind=engine)

SessionPrueba = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

modulo_repository.SessionLocal = SessionPrueba

repo = EstacionamientoRepository()
gestor = GestorEstacionamiento()

try:
    fecha = datetime(2026, 11, 30, 12, 0)

    for patente in ("CONS001", "CONS002"):
        gestor.registrar_vehiculo(
            patente, "Responsable", "123456789"
        )
        repo.registrar_vehiculo(
            patente, "Responsable", "123456789"
        )

    for patente, modalidad, segundos in (
        ("CONS001", "por_minuto", 70),
        ("CONS002", "diaria", 3600)
    ):
        estadia = gestor.registrar_ingreso(
            patente, modalidad, fecha
        )

        estadia_bd = repo.registrar_estadia(
            patente, estadia.modalidad.nombre,
            estadia.fecha_ingreso
        )

        resultado = gestor.registrar_salida(
            patente, fecha + timedelta(seconds=segundos)
        )

        repo.registrar_salida(patente, resultado)

    gestor.registrar_vehiculo(
        "CONS003", "Responsable", "123456789"
    )
    repo.registrar_vehiculo(
        "CONS003", "Responsable", "123456789"
    )

    estadia = gestor.registrar_ingreso(
        "CONS003", "por_minuto", fecha
    )

    repo.registrar_estadia(
        "CONS003", estadia.modalidad.nombre,
        estadia.fecha_ingreso
    )

    presentes = repo.buscar_vehiculos_presentes()
    historial = repo.buscar_historial_estadias()
    pagos = repo.buscar_pagos()
    total = repo.calcular_recaudacion_total()
    por_modalidad = repo.calcular_recaudacion_por_modalidad()

    print("\n--- PRUEBA DE CONSULTAS ---")
    print("Vehículos presentes:", [v.patente for v in presentes])
    print("Total de estadías:", len(historial))
    print("Total de pagos:", len(pagos))
    print("Recaudación total:", total)
    print("Recaudación por modalidad:", por_modalidad)

    assert len(presentes) == 1
    assert presentes[0].patente == "CONS003"
    assert len(historial) == 3
    assert len(pagos) == 2
    assert total == 12060

    print("\n¡TODAS LAS CONSULTAS FUNCIONAN!")

finally:
    repo.cerrar()
    engine.dispose()