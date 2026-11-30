from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import math

class ModalidadCobro(ABC):
    @property
    @abstractmethod
    def nombre(self) -> str:
        pass

    @abstractmethod
    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        pass

    @abstractmethod
    def genera_pago_al_salir(self) -> bool:
        pass

class CobroPorMinuto(ModalidadCobro):
    def __init__(self, tarifa_minuto: int):
        self.tarifa_minuto = tarifa_minuto

    @property
    def nombre(self) -> str:
        return "por_minuto"

    @property
    def tarifa_minuto(self) -> int:
        return self.__tarifa_minuto

    @tarifa_minuto.setter
    def tarifa_minuto(self, valor: int):
        if valor <= 0:
            raise ValueError("La tarifa por minuto debe ser positiva.")
        self.__tarifa_minuto = valor

    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        if fecha_salida < fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        segundos = (fecha_salida - fecha_ingreso).total_seconds()
        minutos = max(1, math.ceil(segundos / 60))
        return minutos * self.__tarifa_minuto

    def genera_pago_al_salir(self) -> bool:
        return True

class CobroDiario(ModalidadCobro):
    def __init__(self, tarifa_diaria: int):
        self.tarifa_diaria = tarifa_diaria

    @property
    def nombre(self) -> str:
        return "diaria"

    @property
    def tarifa_diaria(self) -> int:
        return self.__tarifa_diaria

    @tarifa_diaria.setter
    def tarifa_diaria(self, valor: int):
        if valor <= 0:
            raise ValueError("La tarifa diaria debe ser positiva.")
        self.__tarifa_diaria = valor

    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        if fecha_salida < fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        segundos = (fecha_salida - fecha_ingreso).total_seconds()
        dias = max(1, math.ceil(segundos / 86400))  # 86400 segundos = 24 horas
        return dias * self.__tarifa_diaria

    def genera_pago_al_salir(self) -> bool:
        return True

class CobroMensual(ModalidadCobro):
    def __init__(self, tarifa_mensual: int):
        self.tarifa_mensual = tarifa_mensual

    @property
    def nombre(self) -> str:
        return "mensual"

    @property
    def tarifa_mensual(self) -> int:
        return self.__tarifa_mensual

    @tarifa_mensual.setter
    def tarifa_mensual(self, valor: int):
        if valor <= 0:
            raise ValueError("La tarifa mensual debe ser positiva.")
        self.__tarifa_mensual = valor

    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        if fecha_salida < fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        return 0

    def genera_pago_al_salir(self) -> bool:
        return False

class Vehiculo:
    def __init__(self, patente: str, nombre_responsable: str, contacto_responsable: str):
        self.patente = patente
        self.nombre_responsable = nombre_responsable
        self.contacto_responsable = contacto_responsable

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("La patente no puede estar vacía.")
        self.__patente = valor.strip().upper()

    @property
    def nombre_responsable(self) -> str:
        return self.__nombre_responsable

    @nombre_responsable.setter
    def nombre_responsable(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("El nombre del responsable no puede estar vacío.")
        self.__nombre_responsable = valor.strip()

    @property
    def contacto_responsable(self) -> str:
        return self.__contacto_responsable

    @contacto_responsable.setter
    def contacto_responsable(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("El contacto del responsable no puede estar vacío.")
        self.__contacto_responsable = valor.strip()

class Suscripcion:
    def __init__(self, patente: str, fecha_inicio: datetime, tarifa_pago: int):
        self.patente = patente
        self.tarifa_pago = tarifa_pago
        self.__fecha_inicio = fecha_inicio
        self.__fecha_fin = fecha_inicio + timedelta(days=30)

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("La patente no puede estar vacía.")
        self.__patente = valor.strip().upper()

    @property
    def fecha_inicio(self) -> datetime:
        return self.__fecha_inicio

    @property
    def fecha_fin(self) -> datetime:
        return self.__fecha_fin

    @property
    def tarifa_pago(self) -> int:
        return self.__tarifa_pago

    @tarifa_pago.setter
    def tarifa_pago(self, valor: int):
        if valor <= 0:
            raise ValueError("El pago de la suscripción debe ser positivo.")
        self.__tarifa_pago = valor

    def esta_vigente(self, fecha_referencia: datetime) -> bool:
        return self.__fecha_inicio <= fecha_referencia < self.__fecha_fin # Incluye instante de inicio y excluye instante de término
    def restaurar_fecha_fin(self, fecha_fin: datetime):
        if fecha_fin <= self.__fecha_inicio:
            raise ValueError("La fecha de término debe ser posterior al inicio.")

        self.__fecha_fin = fecha_fin

class Estadia:
    def __init__(self, patente: str, modalidad: ModalidadCobro, fecha_ingreso: datetime):
        self.patente = patente
        self.__modalidad = modalidad
        self.__fecha_ingreso = fecha_ingreso
        self.__fecha_salida = None
        self.__monto_pagado = None
        self.__activa = True

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("La patente no puede estar vacía.")
        self.__patente = valor.strip().upper()

    @property
    def modalidad(self) -> ModalidadCobro:
        return self.__modalidad

    @property
    def fecha_ingreso(self) -> datetime:
        return self.__fecha_ingreso

    @property
    def fecha_salida(self) -> datetime | None:
        return self.__fecha_salida

    @property
    def monto_pagado(self) -> int | None:
        return self.__monto_pagado

    @property
    def activa(self) -> bool:
        return self.__activa

    @property
    def duracion(self) -> timedelta | None:
        if self.__fecha_salida is None:
            return None
        return self.__fecha_salida - self.__fecha_ingreso

    def finalizar_estadia(self, fecha_salida: datetime) -> int:
        if not self.__activa:
            raise ValueError("Esta estadía ya fue finalizada.")

        monto = self.__modalidad.calcular_importe(self.__fecha_ingreso, fecha_salida)

        self.__fecha_salida = fecha_salida
        self.__monto_pagado = monto
        self.__activa = False
        return monto


    def restaurar_estado(self, fecha_salida: datetime | None, monto_pagado: int | None):
        if fecha_salida is None:
            if monto_pagado is not None:
                raise ValueError("Una estadía activa no puede tener un monto pagado.")

            self.__fecha_salida = None
            self.__monto_pagado = None
            self.__activa = True
            return

        if fecha_salida < self.__fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior al ingreso.")

        if monto_pagado is None or monto_pagado < 0:
            raise ValueError("El monto de una estadía finalizada no es válido.")

        self.__fecha_salida = fecha_salida
        self.__monto_pagado = monto_pagado
        self.__activa = False


class Pago:
    MODALIDADES_VALIDAS = ("por_minuto", "diaria", "mensual")

    def __init__(
        self,
        patente: str,
        monto: int,
        modalidad: str,
        fecha_registro: datetime,
        motivo: str | None = None,
        concepto: str | None = None
    ):
        self.patente = patente
        self.monto = monto
        self.modalidad = modalidad
        self.__fecha_registro = fecha_registro
        self.motivo = concepto if concepto is not None else motivo

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str):
        if not valor or not valor.strip():
            raise ValueError("La patente del pago no puede estar vacía.")
        self.__patente = valor.strip().upper()

    @property
    def monto(self) -> int:
        return self.__monto

    @monto.setter
    def monto(self, valor: int):
        if valor <= 0:
            raise ValueError("El monto del pago debe ser positivo.")
        self.__monto = valor

    @property
    def modalidad(self) -> str:
        return self.__modalidad

    @modalidad.setter
    def modalidad(self, valor: str):
        if valor not in self.MODALIDADES_VALIDAS:
            raise ValueError(f"Modalidad de pago inválida: {valor}.")
        self.__modalidad = valor

    @property
    def fecha_registro(self) -> datetime:
        return self.__fecha_registro

    @property
    def motivo(self) -> str | None:
        return self.__motivo

    @motivo.setter
    def motivo(self, valor: str | None):
        if valor is None or not valor.strip():
            self.__motivo = None
        else:
            self.__motivo = valor.strip()

    @property
    def concepto(self) -> str | None:
        return self.__motivo

    @concepto.setter
    def concepto(self, valor: str | None):
        self.motivo = valor

class GestorEstacionamiento:
    def __init__(
        self,
        tarifa_minuto: int = 30,
        tarifa_diaria: int = 12000,
        tarifa_mensual: int = 85000,
        repositorio=None
    ):
        self.tarifa_minuto = tarifa_minuto
        self.tarifa_diaria = tarifa_diaria
        self.tarifa_mensual = tarifa_mensual

        self.__vehiculos: dict[str, Vehiculo] = {}
        self.__suscripciones: list[Suscripcion] = []
        self.__estadias: list[Estadia] = []
        self.__pagos: list[Pago] = []

        self.__repositorio = repositorio

        if self.__repositorio is not None:
            self._cargar_datos()

    def _cargar_datos(self):
        # 1. Recuperar vehículos
        vehiculos_db = self.__repositorio.listar_vehiculos()

        for vehiculo_db in vehiculos_db:
            vehiculo = Vehiculo(
                vehiculo_db.patente,
                vehiculo_db.nombre_responsable,
                vehiculo_db.contacto_responsable
            )

            self.__vehiculos[vehiculo.patente] = vehiculo

        # 2. Recuperar suscripciones
        suscripciones_db = self.__repositorio.buscar_suscripciones()

        for suscripcion_db in suscripciones_db:
            suscripcion = Suscripcion(
                patente=suscripcion_db.vehiculo.patente,
                fecha_inicio=suscripcion_db.fecha_inicio,
                tarifa_pago=suscripcion_db.tarifa_pago
            )

            suscripcion.restaurar_fecha_fin(
                suscripcion_db.fecha_fin
            )

            self.__suscripciones.append(suscripcion)

        # 3. Recuperar estadías, activas y finalizadas
        estadias_db = self.__repositorio.buscar_historial_estadias()

        for estadia_db in estadias_db:
            modalidades = {
                "por_minuto": CobroPorMinuto(self.__tarifa_minuto),
                "diaria": CobroDiario(self.__tarifa_diaria),
                "mensual": CobroMensual(self.__tarifa_mensual)
            }

            modalidad = modalidades.get(estadia_db.modalidad)

            if modalidad is None:
                raise ValueError(
                    f"Modalidad desconocida en la base de datos: "
                    f"{estadia_db.modalidad}"
                )

            estadia = Estadia(
                patente=estadia_db.vehiculo.patente,
                modalidad=modalidad,
                fecha_ingreso=estadia_db.fecha_ingreso
            )

            estadia.restaurar_estado(
                estadia_db.fecha_salida,
                estadia_db.monto_pagado
            )

            self.__estadias.append(estadia)

        # 4. Recuperar pagos sin crear registros nuevos
        pagos_db = self.__repositorio.buscar_pagos()

        for pago_db in pagos_db:
            pago = Pago(
                patente=pago_db.vehiculo.patente,
                monto=pago_db.monto,
                modalidad=pago_db.modalidad,
                fecha_registro=pago_db.fecha_registro,
                concepto=pago_db.concepto
            )

            self.__pagos.append(pago)

    @property
    def tarifa_minuto(self) -> int:
        return self.__tarifa_minuto

    @tarifa_minuto.setter
    def tarifa_minuto(self, valor: int):
        if valor <= 0:
            raise ValueError("La tarifa por minuto debe ser positiva.")
        self.__tarifa_minuto = valor

    @property
    def tarifa_diaria(self) -> int:
        return self.__tarifa_diaria

    @tarifa_diaria.setter
    def tarifa_diaria(self, valor: int):
        if valor <= 0:
            raise ValueError("La tarifa diaria debe ser positiva.")
        self.__tarifa_diaria = valor

    @property
    def tarifa_mensual(self) -> int:
        return self.__tarifa_mensual

    @tarifa_mensual.setter
    def tarifa_mensual(self, valor: int):
        if valor <= 0:
            raise ValueError("La tarifa mensual debe ser positiva.")
        self.__tarifa_mensual = valor


    def registrar_vehiculo(self, patente: str, nombre_responsable: str, contacto_responsable: str) -> Vehiculo:
        vehiculo = Vehiculo(patente, nombre_responsable, contacto_responsable)

        if vehiculo.patente in self.__vehiculos:
            raise ValueError(
                f"Ya existe un vehículo registrado con la patente {vehiculo.patente}."
            )

        if self.__repositorio is not None:
            self.__repositorio.registrar_vehiculo(
                vehiculo.patente,
                vehiculo.nombre_responsable,
                vehiculo.contacto_responsable
            )

        self.__vehiculos[vehiculo.patente] = vehiculo
        return vehiculo


    def contratar_suscripcion(self, patente: str, fecha_inicio: datetime | None = None) -> tuple[Suscripcion, Pago]:
        if not patente or not patente.strip():
            raise ValueError("Debe ingresar una patente válida.")

        patente_limpia = patente.strip().upper()

        if patente_limpia not in self.__vehiculos:
            raise ValueError(
                f"No existe un vehículo registrado con la patente {patente_limpia}."
            )

        fecha_inicio = fecha_inicio or datetime.now()

        validar_suscripcion_nueva(
            patente_limpia,
            fecha_inicio,
            self.__suscripciones
        )

        suscripcion = Suscripcion(
            patente_limpia,
            fecha_inicio,
            self.__tarifa_mensual
        )

        pago = Pago(
            patente=patente_limpia,
            monto=self.__tarifa_mensual,
            modalidad="mensual",
            fecha_registro=fecha_inicio,
            concepto="Contratación suscripción mensual (30 días)"
        )

        if self.__repositorio is not None:
            self.__repositorio.registrar_suscripcion(
                patente_limpia,
                fecha_inicio,
                self.__tarifa_mensual
            )

        self.__suscripciones.append(suscripcion)
        self.__pagos.append(pago)

        return suscripcion, pago


    def tiene_suscripcion_vigente(self, patente: str, fecha_referencia: datetime) -> bool:
        patente_limpia = patente.strip().upper()
        return any(
            sub.patente == patente_limpia and sub.esta_vigente(fecha_referencia)
            for sub in self.__suscripciones
        )


    def registrar_ingreso(self, patente: str, modalidad_elegida: str | None = None, fecha_ingreso: datetime | None = None) -> Estadia:
        if not patente or not patente.strip():
            raise ValueError("Debe ingresar una patente válida.")

        patente_limpia = patente.strip().upper()

        if patente_limpia not in self.__vehiculos:
            raise ValueError(
                f"No existe un vehículo registrado con la patente {patente_limpia}."
            )

        validar_ingreso_permitido(patente_limpia, self.__estadias)

        fecha_ingreso = fecha_ingreso or datetime.now()

        if self.tiene_suscripcion_vigente(patente_limpia, fecha_ingreso):
            modalidad = CobroMensual(self.__tarifa_mensual)
        else:
            if modalidad_elegida == "por_minuto":
                modalidad = CobroPorMinuto(self.__tarifa_minuto)
            elif modalidad_elegida == "diaria":
                modalidad = CobroDiario(self.__tarifa_diaria)
            elif modalidad_elegida == "mensual":
                raise ValueError(
                    f"El vehículo {patente_limpia} no posee una suscripción mensual vigente. "
                    "Seleccione modalidad 'por_minuto' o 'diaria'."
                )
            else:
                raise ValueError(
                    "Debe seleccionar una modalidad válida: 'por_minuto' o 'diaria'."
                )

        estadia = Estadia(patente_limpia, modalidad, fecha_ingreso)

        if self.__repositorio is not None:
            self.__repositorio.registrar_estadia(
                patente_limpia,
                modalidad.nombre,
                fecha_ingreso
            )

        self.__estadias.append(estadia)
        return estadia


    def registrar_salida(self, patente: str, fecha_salida: datetime | None = None) -> dict:
        if not patente or not patente.strip():
            raise ValueError("Debe ingresar una patente válida.")

        patente_limpia = patente.strip().upper()

        estadia_activa = next(
            (
                e for e in self.__estadias
                if e.patente == patente_limpia and e.activa
            ),
            None
        )

        if estadia_activa is None:
            raise ValueError(
                f"El vehículo con patente {patente_limpia} no tiene una estadía activa."
            )

        fecha_salida = fecha_salida or datetime.now()
        monto = estadia_activa.finalizar_estadia(fecha_salida)

        pago_creado = None

        if estadia_activa.modalidad.genera_pago_al_salir():
            pago_creado = Pago(
                patente=patente_limpia,
                monto=monto,
                modalidad=estadia_activa.modalidad.nombre,
                fecha_registro=fecha_salida,
                concepto=f"Cobro estadía ({estadia_activa.modalidad.nombre})"
            )

        resultado = {
            "estadia": estadia_activa,
            "duracion": estadia_activa.duracion,
            "monto": monto,
            "modalidad": estadia_activa.modalidad.nombre,
            "pago": pago_creado
        }

        if self.__repositorio is not None:
            try:
                self.__repositorio.registrar_salida(
                    patente_limpia,
                    resultado
                )
            except Exception:
                estadia_activa.restaurar_estado(None, None)
                raise

        if pago_creado is not None:
            self.__pagos.append(pago_creado)

        return resultado


def validar_ingreso_permitido(patente: str, estadias_activas: list[Estadia]):
    patente_limpia = patente.strip().upper()
    for estadia in estadias_activas:
        if estadia.patente == patente_limpia and estadia.activa:
            raise ValueError(f"El vehículo con patente {patente_limpia} ya tiene una estadía activa.")




def validar_suscripcion_nueva(
    patente: str,
    fecha_inicio: datetime,
    suscripciones_existentes: list[Suscripcion]
):
    patente_limpia = patente.strip().upper()
    fecha_fin_nueva = fecha_inicio + timedelta(days=30)

    for sub in suscripciones_existentes:
        if sub.patente == patente_limpia:
            if not (
                fecha_fin_nueva <= sub.fecha_inicio
                or fecha_inicio >= sub.fecha_fin
            ):
                raise ValueError(
                    f"El vehículo {patente_limpia} ya posee "
                    "una suscripción en ese período."
                )
