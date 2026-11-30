
from functools import reduce


def filtrar_pagos_por_modalidad(pagos, modalidad):
    """
    Devuelve los pagos correspondientes a una modalidad.
    No modifica la colección original.
    """
    return list(
        filter(
            lambda pago: pago.modalidad == modalidad,
            pagos
        )
    )


def obtener_montos(pagos):
    """
    Extrae los montos de una colección de pagos.
    """
    return list(
        map(
            lambda pago: pago.monto,
            pagos
        )
    )


def calcular_total_recaudado(pagos):
    """
    Calcula la suma de los montos de los pagos.
    """
    montos = map(lambda pago: pago.monto, pagos)

    return reduce(
        lambda acumulado, monto: acumulado + monto,
        montos,
        0
    )


def resumir_recaudacion_por_modalidad(pagos):
    """
    Agrupa los montos recaudados según la modalidad.
    """
    return reduce(
        lambda resumen, pago: {
            **resumen,
            pago.modalidad: (
                resumen.get(pago.modalidad, 0) + pago.monto
            )
        },
        pagos,
        {}
    )
