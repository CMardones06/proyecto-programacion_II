from types import SimpleNamespace
from funciones_de_procesamiento.procesamiento import (
    filtrar_pagos_por_modalidad,
    obtener_montos,
    calcular_total_recaudado,
    resumir_recaudacion_por_modalidad
)

pagos = [
    SimpleNamespace(monto=60, modalidad="por_minuto"),
    SimpleNamespace(monto=12000, modalidad="diaria"),
    SimpleNamespace(monto=90, modalidad="por_minuto")
]

pagos_originales = pagos.copy()

minuto = filtrar_pagos_por_modalidad(pagos, "por_minuto")
montos = obtener_montos(pagos)
total = calcular_total_recaudado(pagos)
resumen = resumir_recaudacion_por_modalidad(pagos)

print("--- PRUEBA DE PROGRAMACIÓN FUNCIONAL ---")
print("Pagos por minuto:", [p.monto for p in minuto])
print("Montos:", montos)
print("Total recaudado:", total)
print("Resumen por modalidad:", resumen)

assert len(minuto) == 2
assert montos == [60, 12000, 90]
assert total == 12150
assert resumen == {
    "por_minuto": 150,
    "diaria": 12000
}
assert pagos == pagos_originales

print("\n¡TODAS LAS FUNCIONES FUNCIONAN!")
