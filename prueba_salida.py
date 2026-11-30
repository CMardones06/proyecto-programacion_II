from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from persistencia.database import Base
from persistencia.models import Estadia, Pago
from persistencia.repository import EstacionamientoRepository
from logica_p.logica import GestorEstacionamiento

engine_test = create_engine("sqlite:///:memory:")
Base.metadata.create_all(bind=engine_test)

SessionTest = sessionmaker(bind=engine_test)

import persistencia.repository as repository_module
repository_module.SessionLocal = SessionTest

repositorio = EstacionamientoRepository()
gestor = GestorEstacionamiento()

repositorio.registrar_vehiculo(
    patente="TEST456",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

gestor.registrar_vehiculo(
    patente="TEST456",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

fecha_ingreso = datetime(2026, 11, 30, 9, 0)

estadia_logica = gestor.registrar_ingreso(
    patente="TEST456",
    modalidad_elegida="por_minuto",
    fecha_ingreso=fecha_ingreso
)

repositorio.registrar_estadia(
    patente="TEST456",
    modalidad=estadia_logica.modalidad.nombre,
    fecha_ingreso=fecha_ingreso
)

fecha_salida = fecha_ingreso + timedelta(seconds=70)

resultado = gestor.registrar_salida(
    patente="TEST456",
    fecha_salida=fecha_salida
)

estadia_guardada, pago_guardado = repositorio.registrar_salida(
    patente="TEST456",
    resultado=resultado
)

print("\n--- RESULTADO DE LA PRUEBA ---")

print("Patente:", estadia_guardada.vehiculo.patente)
print("Fecha de ingreso:", estadia_guardada.fecha_ingreso)
print("Fecha de salida:", estadia_guardada.fecha_salida)
print("EstadÃ­a activa:", estadia_guardada.activa)
print("Monto pagado:", estadia_guardada.monto_pagado)

print("\n--- PAGO ---")

if pago_guardado is not None:
    print("ID:", pago_guardado.id)
    print("Monto:", pago_guardado.monto)
    print("Modalidad:", pago_guardado.modalidad)
    print("EstadÃ­a asociada:", pago_guardado.estadia.id)
else:
    print("No se generÃ³ ningÃºn pago.")

print("\n--- COMPROBACIÃ“N DE SQLITE ---")

print("EstadÃ­as:", repositorio.session.query(Estadia).count())
print("Pagos:", repositorio.session.query(Pago).count())

print("\n--- PRUEBA DE 24 HORAS EXACTAS ---")

repositorio.registrar_vehiculo(
    patente="TEST999",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

gestor.registrar_vehiculo(
    patente="TEST999",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

fecha_ingreso_exacta = datetime(2026, 11, 30, 9, 0)

estadia_exacta = gestor.registrar_ingreso(
    patente="TEST999",
    modalidad_elegida="diaria",
    fecha_ingreso=fecha_ingreso_exacta
)

repositorio.registrar_estadia(
    patente="TEST999",
    modalidad=estadia_exacta.modalidad.nombre,
    fecha_ingreso=fecha_ingreso_exacta
)

fecha_salida_exacta = fecha_ingreso_exacta + timedelta(days=1)

resultado_exacto = gestor.registrar_salida(
    patente="TEST999",
    fecha_salida=fecha_salida_exacta
)

estadia_exacta_guardada, pago_exacto = repositorio.registrar_salida(
    patente="TEST999",
    resultado=resultado_exacto
)

print("Tiempo estacionado:", fecha_salida_exacta - fecha_ingreso_exacta)
print("Monto pagado:", estadia_exacta_guardada.monto_pagado)
print("Pago registrado:", pago_exacto is not None)

print("\n--- PRUEBA DE SUSCRIPCION MENSUAL ---")

repositorio.registrar_vehiculo(
    patente="MENSUAL01",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

gestor.registrar_vehiculo(
    patente="MENSUAL01",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

fecha_inicio_suscripcion = datetime(2026, 11, 30, 9, 0)

suscripcion_logica, pago_logico = gestor.contratar_suscripcion(
    patente="MENSUAL01",
    fecha_inicio=fecha_inicio_suscripcion
)

suscripcion_guardada, pago_suscripcion = repositorio.registrar_suscripcion(
    patente="MENSUAL01",
    fecha_inicio=fecha_inicio_suscripcion,
    tarifa_pago=pago_logico.monto
)

print("Suscripcion registrada:", suscripcion_guardada is not None)
print("Fecha de inicio:", suscripcion_guardada.fecha_inicio)
print("Fecha de termino:", suscripcion_guardada.fecha_fin)
print("Pago de suscripcion:", pago_suscripcion.monto)

fecha_ingreso_mensual = fecha_inicio_suscripcion + timedelta(days=1)

estadia_mensual = gestor.registrar_ingreso(
    patente="MENSUAL01",
    fecha_ingreso=fecha_ingreso_mensual
)

repositorio.registrar_estadia(
    patente="MENSUAL01",
    modalidad=estadia_mensual.modalidad.nombre,
    fecha_ingreso=fecha_ingreso_mensual
)

fecha_salida_mensual = fecha_ingreso_mensual + timedelta(hours=3)

resultado_mensual = gestor.registrar_salida(
    patente="MENSUAL01",
    fecha_salida=fecha_salida_mensual
)

estadia_mensual_guardada, pago_salida_mensual = repositorio.registrar_salida(
    patente="MENSUAL01",
    resultado=resultado_mensual
)

print("\n--- RESULTADO DE LA ESTADIA MENSUAL ---")
print("Modalidad:", estadia_mensual_guardada.modalidad)
print("Monto de la estadia:", estadia_mensual_guardada.monto_pagado)
print("Pago adicional al salir:", pago_salida_mensual)

print("\n--- COMPROBACION DE PAGOS ---")

pagos_mensuales = (
    repositorio.session.query(Pago)
    .filter(Pago.vehiculo_id == suscripcion_guardada.vehiculo_id)
    .all()
)

print("Cantidad de pagos:", len(pagos_mensuales))

for pago in pagos_mensuales:
    print("Pago:", pago.monto, "| Modalidad:", pago.modalidad)

print("Total de pagos en SQLite:", repositorio.session.query(Pago).count())

print("\n--- PRUEBA DE SUSCRIPCION VENCIDA ---")

fecha_vencimiento = datetime(2026, 12, 30, 9, 0)

try:
    gestor.registrar_ingreso(
        patente="MENSUAL01",
        fecha_ingreso=fecha_vencimiento
    )

    print("ERROR: Se permitio el ingreso con suscripcion vencida.")

except ValueError as error:
    print("Ingreso rechazado correctamente.")
    print("Mensaje:", error)

print(
    "Estadias registradas para el vehiculo:",
    len(repositorio.buscar_estadias_por_patente("MENSUAL01"))
)

print("\n--- PRUEBA DE ESTADIAS SIMULTANEAS ---")

fecha_ingreso_activo = datetime(2026, 12, 30, 9, 0)

estadia_activa = gestor.registrar_ingreso(
    patente="MENSUAL01",
    modalidad_elegida="por_minuto",
    fecha_ingreso=fecha_ingreso_activo
)

repositorio.registrar_estadia(
    patente="MENSUAL01",
    modalidad=estadia_activa.modalidad.nombre,
    fecha_ingreso=fecha_ingreso_activo
)

try:
    gestor.registrar_ingreso(
        patente="MENSUAL01",
        modalidad_elegida="diaria",
        fecha_ingreso=fecha_ingreso_activo + timedelta(minutes=1)
    )

    print("ERROR: Se permitieron dos estadias simultaneas.")

except ValueError as error:
    print("Segundo ingreso rechazado correctamente.")
    print("Mensaje:", error)

print(
    "Estadias activas en SQLite:",
    repositorio.session.query(Estadia)
    .filter(Estadia.activa.is_(True))
    .count()
)

repositorio.cerrar()

print("\n--- PRUEBA DE COBRO DIARIO ---")

repositorio.registrar_vehiculo(
    patente="TEST789",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

gestor.registrar_vehiculo(
    patente="TEST789",
    nombre_responsable="Camila",
    contacto_responsable="123456789"
)

fecha_ingreso_diaria = datetime(2026, 11, 30, 9, 0)

estadia_diaria = gestor.registrar_ingreso(
    patente="TEST789",
    modalidad_elegida="diaria",
    fecha_ingreso=fecha_ingreso_diaria
)

repositorio.registrar_estadia(
    patente="TEST789",
    modalidad=estadia_diaria.modalidad.nombre,
    fecha_ingreso=fecha_ingreso_diaria
)

fecha_salida_diaria = fecha_ingreso_diaria + timedelta(days=1, minutes=1)

resultado_diario = gestor.registrar_salida(
    patente="TEST789",
    fecha_salida=fecha_salida_diaria
)

estadia_diaria_guardada, pago_diario = repositorio.registrar_salida(
    patente="TEST789",
    resultado=resultado_diario
)

print("Tiempo estacionado:", fecha_salida_diaria - fecha_ingreso_diaria)
print("Modalidad:", estadia_diaria_guardada.modalidad)
print("Monto pagado:", estadia_diaria_guardada.monto_pagado)
print("Pago registrado:", pago_diario is not None)
print("Total de estadÃ­as:", repositorio.session.query(Estadia).count())
print("Total de pagos:", repositorio.session.query(Pago).count())

engine_test.dispose()
