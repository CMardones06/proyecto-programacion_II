from sqlalchemy.exc import SQLAlchemyError
from .database import SessionLocal
from .models import Vehiculo, Estadia, Suscripcion, Pago
from datetime import timedelta
from sqlalchemy import func

class EstacionamientoRepository:

    def __init__(self):
        self.session = SessionLocal()

    def cerrar(self):
        self.session.close()

    def guardar(self, objeto):
        try:
            self.session.add(objeto)
            self.session.commit()
            self.session.refresh(objeto)
            return objeto

        except SQLAlchemyError:
            self.session.rollback()
            raise

    def registrar_vehiculo(self, patente, nombre_responsable, contacto_responsable):
        vehiculo = Vehiculo(
            patente=patente,
            nombre_responsable=nombre_responsable,
            contacto_responsable=contacto_responsable
        )

        return self.guardar(vehiculo)

    def buscar_vehiculo_por_patente(self, patente):
        return (
            self.session.query(Vehiculo)
            .filter(Vehiculo.patente == patente)
            .first()
        )

    def registrar_estadia(self, patente, modalidad, fecha_ingreso):
        vehiculo = self.buscar_vehiculo_por_patente(patente)

        if vehiculo is None:
            raise ValueError("No existe un vehículo con esa patente.")

        estadia = Estadia(
            vehiculo=vehiculo,
            modalidad=modalidad,
            fecha_ingreso=fecha_ingreso,
            activa=True
        )

        return self.guardar(estadia)

    def buscar_estadias_por_patente(self, patente):
        return(
            self.session.query(Estadia)
            .join(Vehiculo)
            .filter(Vehiculo.patente == patente)
            .order_by(Estadia.fecha_ingreso.desc())
            .all()
        )

    def buscar_estadia_activa(self, patente):
        patente = patente.strip().upper()

        return(
            self.session.query(Estadia)
            .join(Vehiculo)
            .filter(
                Vehiculo.patente == patente,
                Estadia.activa == True
            )
            .first()
        )

    def registrar_suscripcion(self, patente, fecha_inicio, tarifa_pago):
        patente = patente.strip().upper()

        if tarifa_pago <= 0:
            raise ValueError("La tarifa debe ser mayor que cero.")

        vehiculo = self.buscar_vehiculo_por_patente(patente)

        if vehiculo is None:
            raise ValueError("No existe un vehiculo con esa patente.")

        fecha_fin = fecha_inicio + timedelta(days=30)

        suscripcion_existente = (
            self.session.query(Suscripcion)
            .filter(
                Suscripcion.vehiculo_id == vehiculo.id,
                Suscripcion.fecha_inicio < fecha_fin,
                Suscripcion.fecha_fin > fecha_inicio
            )
            .first()
        )

        if suscripcion_existente is not None:
            raise ValueError("El vehiculo ya tiene una suscripcion en ese periodo")

        suscripcion = Suscripcion(
            vehiculo=vehiculo,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            tarifa_pago=tarifa_pago
        )

        pago = Pago(
            vehiculo=vehiculo,
            suscripcion=suscripcion,
            monto=tarifa_pago,
            modalidad="mensual",
            fecha_registro=fecha_inicio,
            concepto="Contratación suscripción mensual (30 dias)"
        )

        try:
            self.session.add(suscripcion)
            self.session.add(pago)
            self.session.commit()
            self.session.refresh(suscripcion)
            self.session.refresh(pago)

            return suscripcion, pago

        except SQLAlchemyError:
            self.session.rollback()
            raise

    def registrar_salida(self, patente, resultado):
        patente = patente.strip().upper()

        estadia = self.buscar_estadia_activa(patente)

        if estadia is None:
            raise ValueError(
                "El vehiculo no tiene una estadia activa."
            )

        if not isinstance(resultado, dict) or "estadia" not in resultado:
            raise ValueError("El resultado de la salida no es valido.")

        if "monto" not in resultado or "pago" not in resultado:
            raise ValueError("Faltan datos del resultado de la salida.")

        estadia_logica = resultado["estadia"]

        if estadia_logica.activa:
            raise ValueError(
                "La estadia de la logica todavia no ha sido finalizada."
            )

        if estadia_logica.patente != patente:
            raise ValueError(
                "La patente de la estadia no coincide."
                )

        if estadia_logica.fecha_salida is None:
            raise ValueError("La estadia no tiene fecha de salida.")

        if estadia_logica.fecha_salida < estadia.fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior al ingreso.")

        pago_logico = resultado["pago"]

        try:
            estadia.fecha_salida = estadia_logica.fecha_salida
            estadia.monto_pagado = resultado["monto"]
            estadia.activa = False

            pago_guardado = None

            if pago_logico is not None:
                pago = Pago(
                    vehiculo_id=estadia.vehiculo_id,
                    estadia=estadia,
                    monto=pago_logico.monto,
                    modalidad=pago_logico.modalidad,
                    fecha_registro=pago_logico.fecha_registro,
                    concepto=pago_logico.concepto
                )

                self.session.add(pago)
                pago_guardado = pago

            self.session.commit()

            self.session.refresh(estadia)

            if pago_guardado is not None:
                self.session.refresh(pago_guardado)

            return estadia, pago_guardado

        except SQLAlchemyError:
            self.session.rollback()
            raise

    def listar_vehiculos(self):
        return (
            self.session.query(Vehiculo)
            .order_by(Vehiculo.patente)
            .all()
        )

    def buscar_suscripciones(self, patente=None):
        consulta = self.session.query(Suscripcion).join(Vehiculo)

        if patente:
            consulta = consulta.filter(
                Vehiculo.patente == patente.strip().upper()
            )

        return (
            consulta
            .order_by(Suscripcion.fecha_inicio.desc())
            .all()
        )

    def buscar_estadias_activas(self):
        return (
            self.session.query(Estadia)
            .join(Vehiculo)
            .filter(Estadia.activa.is_(True))
            .order_by(Estadia.fecha_ingreso)
            .all()
        )

    def buscar_vehiculos_presentes(self):
        return (
            self.session.query(Vehiculo)
            .join(Estadia)
            .filter(Estadia.activa.is_(True))
            .distinct()
            .order_by(Vehiculo.patente)
            .all()
        )

    def buscar_historial_estadias(
        self,
        patente=None,
        modalidad=None,
        fecha_desde=None,
        fecha_hasta=None
    ):
        consulta = self.session.query(Estadia).join(Vehiculo)

        if patente:
            consulta = consulta.filter(
                Vehiculo.patente == patente.strip().upper()
            )

        if modalidad:
            consulta = consulta.filter(
                Estadia.modalidad == modalidad
            )

        if fecha_desde:
            consulta = consulta.filter(
                Estadia.fecha_ingreso >= fecha_desde
            )

        if fecha_hasta:
            consulta = consulta.filter(
                Estadia.fecha_ingreso <= fecha_hasta
            )

        return (
            consulta
            .order_by(Estadia.fecha_ingreso.desc())
            .all()
        )

    def buscar_pagos(
        self,
        patente=None,
        modalidad=None,
        fecha_desde=None,
        fecha_hasta=None
    ):
        consulta = self.session.query(Pago).join(Vehiculo)

        if patente:
            consulta = consulta.filter(
                Vehiculo.patente == patente.strip().upper()
            )

        if modalidad:
            consulta = consulta.filter(
                Pago.modalidad == modalidad
            )

        if fecha_desde:
            consulta = consulta.filter(
                Pago.fecha_registro >= fecha_desde
            )

        if fecha_hasta:
            consulta = consulta.filter(
                Pago.fecha_registro <= fecha_hasta
            )

        return (
            consulta
            .order_by(Pago.fecha_registro.desc())
            .all()
        )

    def calcular_recaudacion_total(
        self,
        fecha_desde=None,
        fecha_hasta=None
    ):
        consulta = self.session.query(
            func.coalesce(func.sum(Pago.monto), 0)
        )

        if fecha_desde:
            consulta = consulta.filter(
                Pago.fecha_registro >= fecha_desde
            )

        if fecha_hasta:
            consulta = consulta.filter(
                Pago.fecha_registro <= fecha_hasta
            )

        return consulta.scalar()

    def calcular_recaudacion_por_modalidad(
        self,
        fecha_desde=None,
        fecha_hasta=None
    ):
        consulta = self.session.query(
            Pago.modalidad,
            func.sum(Pago.monto)
        )

        if fecha_desde:
            consulta = consulta.filter(
                Pago.fecha_registro >= fecha_desde
            )

        if fecha_hasta:
            consulta = consulta.filter(
                Pago.fecha_registro <= fecha_hasta
            )

        return (
            consulta
            .group_by(Pago.modalidad)
            .order_by(Pago.modalidad)
            .all()
        )
