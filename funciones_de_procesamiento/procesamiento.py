from functools import reduce


def filtrar_pagos_por_modalidad(pagos, modalidad):
    return list(
        filter(
            lambda pago: pago.modalidad == modalidad,
            pagos
        )
    )


def obtener_montos(pagos):
    return list(
        map(
            lambda pago: pago.monto,
            pagos
        )
    )


def calcular_total_recaudado(pagos):
    montos = map(lambda pago: pago.monto, pagos)

    return reduce(
        lambda acumulado, monto: acumulado + monto,
        montos,
        0
    )


def resumir_recaudacion_por_modalidad(pagos):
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
