from datetime import datetime, timedelta
from persistencia.database import inicializar_base_datos, SessionLocal
from persistencia.models import Vehiculo, Estadia, Suscripcion, Pago


def insertar_datos_ejemplo():
    inicializar_base_datos()
    session = SessionLocal()
    try:
        ejemplos = [
            ("DEMO001", "Ana Ejemplo", "+56911111111"),
            ("DEMO002", "Bruno Ejemplo", "+56922222222"),
            ("DEMO003", "Carla Ejemplo", "+56933333333"),
        ]
        vehiculos = {}
        for patente, nombre, contacto in ejemplos:
            vehiculo = session.query(Vehiculo).filter_by(patente=patente).first()
            if vehiculo is None:
                vehiculo = Vehiculo(patente=patente, nombre_responsable=nombre,
                                   contacto_responsable=contacto)
                session.add(vehiculo)
            vehiculos[patente] = vehiculo
        session.flush()

        v1 = vehiculos["DEMO001"]
        if not session.query(Estadia).filter_by(vehiculo_id=v1.id).first():
            ingreso = datetime(2026, 11, 20, 9, 0, 0)
            salida = datetime(2026, 11, 20, 9, 3, 10)
            estadia = Estadia(vehiculo=v1, modalidad="por_minuto",
                              fecha_ingreso=ingreso, fecha_salida=salida,
                              monto_pagado=120, activa=False)
            session.add(estadia)
            session.flush()
            session.add(Pago(vehiculo=v1, estadia=estadia, monto=120,
                             modalidad="por_minuto", fecha_registro=salida,
                             concepto="Demostración: estadía por minuto"))

        v2 = vehiculos["DEMO002"]
        if not session.query(Estadia).filter_by(vehiculo_id=v2.id).first():
            session.add(Estadia(vehiculo=v2, modalidad="diaria",
                                fecha_ingreso=datetime(2026, 11, 30, 10, 0, 0),
                                activa=True))

        v3 = vehiculos["DEMO003"]
        if not session.query(Suscripcion).filter_by(vehiculo_id=v3.id).first():
            inicio = datetime(2026, 11, 15, 8, 0, 0)
            suscripcion = Suscripcion(vehiculo=v3, fecha_inicio=inicio,
                                      fecha_fin=inicio + timedelta(days=30),
                                      tarifa_pago=85000)
            session.add(suscripcion)
            session.flush()
            session.add(Pago(vehiculo=v3, suscripcion=suscripcion, monto=85000,
                             modalidad="mensual", fecha_registro=inicio,
                             concepto="Demostración: suscripción mensual (30 días)"))
            session.add(Estadia(vehiculo=v3, modalidad="mensual",
                                fecha_ingreso=datetime(2026, 11, 20, 12, 0, 0),
                                activa=True))
        session.commit()
        print("Datos de ejemplo insertados (o ya existentes).")
        print("Patentes: DEMO001, DEMO002 y DEMO003.")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    insertar_datos_ejemplo()
