from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from persistencia.database import Base
from persistencia.models import Vehiculo, Estadia, Suscripcion, Pago
from persistencia.repository import EstacionamientoRepository
from logica_p.logica import GestorEstacionamiento


engine_test = create_engine("sqlite:///:memory:")
Base.metadata.create_all(bind=engine_test)

SessionTest = sessionmaker(bind=engine_test)

import persistencia.repository as repository_module
repository_module.SessionLocal = SessionTest

repositorio = EstacionamientoRepository()

vehiculo = repositorio.registrar_vehiculo(
    patente="TEST123",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

print("VehÃ­culo registrado:")
print("ID:", vehiculo.id)
print("Patente:", vehiculo.patente)
print("Responsable:", vehiculo.nombre_responsable)

vehiculo_encontrado = repositorio.buscar_vehiculo_por_patente("TEST123")

print("\nResultado de la bÃºsqueda:")
print("VehÃ­culo encontrado:", vehiculo_encontrado.patente)

try:
    repositorio.registrar_vehiculo(
        patente="TEST123",
        nombre_responsable="Otro responsable",
        contacto_responsable="987654321"
    )
except Exception as error:
    print("\nError controlado:", type(error).__name__)
    
vehiculo_despues_error = repositorio.buscar_vehiculo_por_patente("TEST123")

print("vehÃ­culo conservado:", vehiculo_despues_error.nombre_responsable)

from datetime import datetime

estadia = repositorio.registrar_estadia(
    patente="TEST123",
    modalidad="diaria",
    fecha_ingreso=datetime(2026, 11, 30, 9, 0)
)

print("\nEstadÃ­a registrada:")
print("ID:", estadia.id)
print("Modalidad:", estadia.modalidad)
print("VehÃ­culo asociado:", estadia.vehiculo.patente)

historial = repositorio.buscar_estadias_por_patente("TEST123")

print("\nhistorial de estadÃ­as:")
print("Cantidad:", len(historial))

for registro in historial:
    print(
        "ID:", registro.id,
        "| Modalidad:", registro.modalidad,
        "| Fecha:", registro.fecha_ingreso
    )

from datetime import datetime

fecha_inicio = datetime(2026, 12, 1, 9, 0)

suscripcion, pago = repositorio.registrar_suscripcion(
    patente="TEST123",
    fecha_inicio=fecha_inicio,
    tarifa_pago=85000
)

print("\nSuscripcion registrada:")
print("ID:", suscripcion.id)
print("Vehiculo:", suscripcion.vehiculo.patente)
print("Inicio:", suscripcion.fecha_inicio)
print("Termino:", suscripcion.fecha_fin)
print("Tarifa:", suscripcion.tarifa_pago)

print("\nPago asociado:")
print("ID:", pago.id)
print("Monto:", pago.monto)
print("Modalidad:", pago.modalidad)
print("Suscripcion asociada:", pago.suscripcion.id)

try:
    repositorio.registrar_suscripcion(
        patente="TEST123",
        fecha_inicio=datetime(2026, 12, 15, 9, 0),
        tarifa_pago=85000
    )
    
except ValueError as error:
    print("\nError controlado:", error)
    
cantidad_suscripciones = repositorio.session.query(Suscripcion).count()
cantidad_pagos = repositorio.session.query(Pago).count()

print("\nComprobacion final:")
print("Cantidad de suscripciones:", cantidad_suscripciones)
print("Cantidad de pagos:", cantidad_pagos)

estadia_activa = repositorio.buscar_estadia_activa("TEST123")

print("\nBusqueda de estadia activa:")

if estadia_activa is not None:
    print("Estadia encontrada:", estadia_activa.id)
    print("Vehiculo:", estadia_activa.vehiculo.patente)
    print("Activa:", estadia_activa.activa)
else:
    print("No se encontro una estadia activa.")

repositorio.cerrar()
engine_test.dispose()
