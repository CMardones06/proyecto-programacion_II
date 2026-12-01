import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from logica_p.logica import GestorEstacionamiento
import persistencia.models
from persistencia.database import inicializar_base_datos
from persistencia.repository import EstacionamientoRepository
from funciones_de_procesamiento.procesamiento import (
    calcular_total_recaudado, resumir_recaudacion_por_modalidad
)

class InterfazEstacionamiento:

    def __init__(self, root: tk.Tk, gestor: GestorEstacionamiento, repositorio=None):
        self.root = root
        self.gestor = gestor
        self.repositorio = repositorio

        self.root.title("Sistema de Gestión de Estacionamiento")
        self.root.geometry("980x650")
        self.root.minsize(820, 560)
        self.root.resizable(True, True)

        self._configurar_estilos()
        self._construir_interfaz()

    def _construir_interfaz(self):
        marco_superior = ttk.Frame(self.root, padding=10)
        marco_superior.pack(fill="x")

        ttk.Label(
            marco_superior,
            text="Control de Operaciones y Cobros",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w")

        tarifas_texto = (
            f"Tarifas: Por minuto ${self.gestor.tarifa_minuto:,} | "
            f"Diaria ${self.gestor.tarifa_diaria:,} | "
            f"Mensual ${self.gestor.tarifa_mensual:,}"
        ).replace(",", ".")
        ttk.Label(marco_superior, text=tarifas_texto, foreground="#444444").pack(anchor="w")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self._crear_tab_vehiculos()
        self._crear_tab_ingresos()
        self._crear_tab_salidas()
        self._crear_tab_suscripciones()

        if self.repositorio is not None:
            self._crear_tab_vehiculos_presentes()
            self._crear_tab_historial()
            self._crear_tab_pagos_recaudacion()

    def _configurar_estilos(self):
        color_fondo = "#C7A1D6"     
        color_pestana = "#7B69CC"  

        self.root.configure(bg="#7537CA")

        estilo = ttk.Style()
        estilo.theme_use("clam")  

        estilo.configure("TFrame", background="#D7A5E7")
        estilo.configure("TLabel", background="#D7A5E7")
        estilo.configure("TLabelframe", background="#B286EC")
        estilo.configure("TLabelframe.Label", background="#B286EC")
        estilo.configure("TNotebook", background="#B286EC")
        estilo.configure("TNotebook.Tab", background="#A174DB")
        estilo.map("TNotebook.Tab", background=[("selected", "#D7A5E7")])
        estilo.configure( "TButton", background="#4F2DE2", foreground="#FFFFFF", padding=(10, 6))
        estilo.map("TButton", background=[
        ("active", "#391DD8"),  
        ("pressed", "#1E40AF")  
    ]
)

    # ==========================================
    # UTILIDADES DE INTERFAZ
    # ==========================================

    def _parsear_fecha_opcional(self, texto: str) -> datetime | None:
        texto = texto.strip()
        if not texto:
            return None

        for formato in ("%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M"):
            try:
                return datetime.strptime(texto, formato)
            except ValueError:
                continue

        raise ValueError(
            "Formato de fecha inválido. Use 'DD-MM-AAAA HH:MM' o 'DD-MM-AAAA HH:MM:SS' "
            "(o déjelo vacío para usar la fecha y hora actual)."
        )

    def _formatear_duracion(self, duracion) -> str:
        total_segundos = int(duracion.total_seconds())
        horas, resto = divmod(total_segundos, 3600)
        minutos, segundos = divmod(resto, 60)
        return f"{horas} h {minutos} min {segundos} s"

    def _formatear_pesos(self, monto: int) -> str:
        return f"${monto:,}".replace(",", ".")

    def _actualizar_consultas(self):
        """Actualiza las tablas de consulta si ya fueron creadas."""
        for nombre_metodo in (
            "_actualizar_vehiculos_presentes",
            "_actualizar_historial",
            "_actualizar_pagos",
        ):
            metodo = getattr(self, nombre_metodo, None)
            if callable(metodo):
                metodo()

    # ==========================================
    # PESTAÑA 1: REGISTRAR VEHÍCULO
    # ==========================================

    def _crear_tab_vehiculos(self):
        tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(tab, text="Vehículos")

        ttk.Label(tab, text="Registrar nuevo vehículo", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15)
        )

        ttk.Label(tab, text="Patente:").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_veh_patente = ttk.Entry(tab, width=32)
        self.entry_veh_patente.grid(row=1, column=1, sticky="w", pady=6)

        ttk.Label(tab, text="Nombre del responsable:").grid(row=2, column=0, sticky="w", pady=6)
        self.entry_veh_nombre = ttk.Entry(tab, width=32)
        self.entry_veh_nombre.grid(row=2, column=1, sticky="w", pady=6)

        ttk.Label(tab, text="Contacto del responsable:").grid(row=3, column=0, sticky="w", pady=6)
        self.entry_veh_contacto = ttk.Entry(tab, width=32)
        self.entry_veh_contacto.grid(row=3, column=1, sticky="w", pady=6)

        ttk.Button(
            tab,
            text="Registrar Vehículo",
            command=self._accion_registrar_vehiculo
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=18)

    def _accion_registrar_vehiculo(self):
        try:
            vehiculo = self.gestor.registrar_vehiculo(
                patente=self.entry_veh_patente.get(),
                nombre_responsable=self.entry_veh_nombre.get(),
                contacto_responsable=self.entry_veh_contacto.get()
            )
            messagebox.showinfo(
                "Vehículo registrado",
                f"Se registró correctamente el vehículo {vehiculo.patente}\n"
                f"Responsable: {vehiculo.nombre_responsable}"
            )
            self.entry_veh_patente.delete(0, tk.END)
            self.entry_veh_nombre.delete(0, tk.END)
            self.entry_veh_contacto.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al registrar vehículo", str(error))
        except Exception as error:
            messagebox.showerror("Error inesperado", f"No se pudo registrar el vehículo.\n{error}")

    # ==========================================
    # PESTAÑA 2: REGISTRAR INGRESO
    # ==========================================

    def _crear_tab_ingresos(self):
        tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(tab, text="Ingresos")

        ttk.Label(tab, text="Registrar ingreso al estacionamiento", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15)
        )

        ttk.Label(tab, text="Patente:").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_ing_patente = ttk.Entry(tab, width=32)
        self.entry_ing_patente.grid(row=1, column=1, sticky="w", pady=6)

        ttk.Label(tab, text="Modalidad (si no tiene suscripción):").grid(row=2, column=0, sticky="w", pady=6)
        self.combo_ing_modalidad = ttk.Combobox(
            tab,
            values=["por_minuto", "diaria"],
            state="readonly",
            width=29
        )
        self.combo_ing_modalidad.set("por_minuto")
        self.combo_ing_modalidad.grid(row=2, column=1, sticky="w", pady=6)

        ttk.Label(tab, text="Fecha y hora (opcional):").grid(row=3, column=0, sticky="w", pady=6)
        self.entry_ing_fecha = ttk.Entry(tab, width=32)
        self.entry_ing_fecha.grid(row=3, column=1, sticky="w", pady=6)

        ttk.Label(
            tab,
            text="Formato: DD-MM-AAAA HH:MM:SS (vacío = ahora).\n"
                 "Si el vehículo posee suscripción vigente, se aplica modalidad mensual automáticamente.",
            foreground="#4F0052",
            font=("Segoe UI", 8)
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(2, 12))

        ttk.Button(
            tab,
            text="Registrar Ingreso",
            command=self._accion_registrar_ingreso
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=6)

    def _accion_registrar_ingreso(self):
        try:
            fecha_ingreso = self._parsear_fecha_opcional(self.entry_ing_fecha.get())
            estadia = self.gestor.registrar_ingreso(
                patente=self.entry_ing_patente.get(),
                modalidad_elegida=self.combo_ing_modalidad.get(),
                fecha_ingreso=fecha_ingreso
            )
            self._actualizar_consultas()
            messagebox.showinfo(
                "Ingreso registrado",
                f"Patente: {estadia.patente}\n"
                f"Hora de ingreso: {estadia.fecha_ingreso.strftime('%d-%m-%Y %H:%M:%S')}\n"
                f"Modalidad asignada: {estadia.modalidad.nombre}"
            )
            self.entry_ing_patente.delete(0, tk.END)
            self.entry_ing_fecha.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al registrar ingreso", str(error))
        except Exception as error:
            messagebox.showerror("Error inesperado", f"No se pudo registrar el ingreso.\n{error}")

    # ==========================================
    # PESTAÑA 3: REGISTRAR SALIDA
    # ==========================================

    def _crear_tab_salidas(self):
        tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(tab, text="Salidas")

        ttk.Label(tab, text="Registrar salida y calcular cobro", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15)
        )

        ttk.Label(tab, text="Patente:").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_sal_patente = ttk.Entry(tab, width=32)
        self.entry_sal_patente.grid(row=1, column=1, sticky="w", pady=6)

        ttk.Label(tab, text="Fecha y hora de salida (opcional):").grid(row=2, column=0, sticky="w", pady=6)
        self.entry_sal_fecha = ttk.Entry(tab, width=32)
        self.entry_sal_fecha.grid(row=2, column=1, sticky="w", pady=6)

        ttk.Label(
            tab,
            text="Formato: DD-MM-AAAA HH:MM:SS (vacío = ahora).",
            foreground="#4F0052",
            font=("Segoe UI", 8)
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(2, 12))

        ttk.Button(
            tab,
            text="Registrar Salida y Cobrar",
            command=self._accion_registrar_salida
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)

        marco_resumen = ttk.LabelFrame(tab, text="Resultado de la última salida", padding=12)
        marco_resumen.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(18, 0))

        self.label_resumen_salida = ttk.Label(
            marco_resumen,
            background="#B286EC",
            text="Aún no se ha registrado ninguna salida.",
            justify="left"
        )
        self.label_resumen_salida.pack(anchor="w")

    def _accion_registrar_salida(self):
        try:
            fecha_salida = self._parsear_fecha_opcional(self.entry_sal_fecha.get())
            resultado = self.gestor.registrar_salida(
                patente=self.entry_sal_patente.get(),
                fecha_salida=fecha_salida
            )

            estadia = resultado["estadia"]
            duracion_txt = self._formatear_duracion(resultado["duracion"])
            monto_txt = self._formatear_pesos(resultado["monto"])

            detalle_pago = (
                "Cobro adicional $0 (cubierto por suscripción mensual)."
                if resultado["pago"] is None
                else f"Pago registrado por {monto_txt}."
            )

            resumen = (
                f"Patente: {estadia.patente}\n"
                f"Modalidad aplicada: {resultado['modalidad']}\n"
                f"Duración: {duracion_txt}\n"
                f"Monto a pagar: {monto_txt}\n"
                f"{detalle_pago}"
            )

            self.label_resumen_salida.config(text=resumen)
            self._actualizar_consultas()
            messagebox.showinfo("Salida registrada", resumen)

            self.entry_sal_patente.delete(0, tk.END)
            self.entry_sal_fecha.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al registrar salida", str(error))
        except Exception as error:
            messagebox.showerror("Error inesperado", f"No se pudo registrar la salida.\n{error}")

    # ==========================================
    # PESTAÑA 4: CONTRATAR SUSCRIPCIÓN MENSUAL
    # ==========================================

    def _crear_tab_suscripciones(self):
        tab = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(tab, text="Suscripciones")

        ttk.Label(tab, text="Contratar suscripción mensual (30 días)", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15)
        )

        ttk.Label(tab, text="Patente:").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_sub_patente = ttk.Entry(tab, width=32)
        self.entry_sub_patente.grid(row=1, column=1, sticky="w", pady=6)

        ttk.Label(tab, text="Fecha de inicio (opcional):").grid(row=2, column=0, sticky="w", pady=6)
        self.entry_sub_fecha = ttk.Entry(tab, width=32)
        self.entry_sub_fecha.grid(row=2, column=1, sticky="w", pady=6)

        ttk.Label(
            tab,
            text=f"Formato: DD-MM-AAAA HH:MM:SS (vacío = ahora).\n"
                 f"Valor fijo: {self._formatear_pesos(self.gestor.tarifa_mensual)} por 30 días consecutivos.",
            foreground="#4F0052",
            font=("Segoe UI", 8)
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(2, 12))

        ttk.Button(
            tab,
            text="Contratar Suscripción",
            command=self._accion_contratar_suscripcion
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)

    def _accion_contratar_suscripcion(self):
        try:
            fecha_inicio = self._parsear_fecha_opcional(self.entry_sub_fecha.get())
            suscripcion, pago = self.gestor.contratar_suscripcion(
                patente=self.entry_sub_patente.get(),
                fecha_inicio=fecha_inicio
            )
            self._actualizar_consultas()
            messagebox.showinfo(
                "Suscripción contratada",
                f"Patente: {suscripcion.patente}\n"
                f"Inicio: {suscripcion.fecha_inicio.strftime('%d-%m-%Y %H:%M:%S')}\n"
                f"Término (exclusivo): {suscripcion.fecha_fin.strftime('%d-%m-%Y %H:%M:%S')}\n"
                f"Pago registrado: {self._formatear_pesos(pago.monto)}"
            )
            self.entry_sub_patente.delete(0, tk.END)
            self.entry_sub_fecha.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al contratar suscripción", str(error))
        except Exception as error:
            messagebox.showerror("Error inesperado", f"No se pudo contratar la suscripción.\n{error}")



    # ==========================================
    # PESTAÑAS DE CONSULTAS Y REPORTES (CAMILA)
    # ==========================================

    def _crear_tabla(self, parent, columnas, encabezados, alturas=12):
        contenedor = ttk.Frame(parent)
        contenedor.pack(fill="both", expand=True, pady=8)
        tabla = ttk.Treeview(contenedor, columns=columnas, show="headings", height=alturas)
        barra_y = ttk.Scrollbar(contenedor, orient="vertical", command=tabla.yview)
        barra_x = ttk.Scrollbar(contenedor, orient="horizontal", command=tabla.xview)
        tabla.configure(yscrollcommand=barra_y.set, xscrollcommand=barra_x.set)
        tabla.grid(row=0, column=0, sticky="nsew")
        barra_y.grid(row=0, column=1, sticky="ns")
        barra_x.grid(row=1, column=0, sticky="ew")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        for columna, encabezado in zip(columnas, encabezados):
            tabla.heading(columna, text=encabezado)
            tabla.column(columna, width=130, minwidth=90, anchor="center")
        return tabla

    def _limpiar_tabla(self, tabla):
        for item in tabla.get_children():
            tabla.delete(item)

    def _fecha_filtro(self, texto, es_fin=False):
        texto = texto.strip()
        if not texto:
            return None
        try:
            fecha = datetime.strptime(texto, "%d-%m-%Y")
            if es_fin:
                return fecha.replace(hour=23, minute=59, second=59)
            return fecha
        except ValueError:
            return self._parsear_fecha_opcional(texto)

    def _crear_tab_vehiculos_presentes(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Vehículos presentes")
        ttk.Label(tab, text="Vehículos que tienen una estadía activa",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Button(tab, text="Actualizar", command=self._actualizar_vehiculos_presentes).pack(anchor="e")
        self.tabla_presentes = self._crear_tabla(
            tab,
            ("patente", "responsable", "contacto", "ingreso", "modalidad"),
            ("Patente", "Responsable", "Contacto", "Fecha de ingreso", "Modalidad")
        )
        self._actualizar_vehiculos_presentes()

    def _actualizar_vehiculos_presentes(self):
        try:
            self._limpiar_tabla(self.tabla_presentes)
            for estadia in self.repositorio.buscar_estadias_activas():
                vehiculo = estadia.vehiculo
                self.tabla_presentes.insert("", "end", values=(
                    vehiculo.patente, vehiculo.nombre_responsable,
                    vehiculo.contacto_responsable,
                    estadia.fecha_ingreso.strftime("%d-%m-%Y %H:%M:%S"),
                    estadia.modalidad
                ))
        except Exception as error:
            messagebox.showerror("Error de consulta", str(error))

    def _crear_tab_historial(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Historial")
        filtros = ttk.LabelFrame(tab, text="Filtros de estadías", padding=8)
        filtros.pack(fill="x")
        ttk.Label(filtros, text="Patente:").grid(row=0, column=0, padx=4)
        self.filtro_hist_patente = ttk.Entry(filtros, width=14)
        self.filtro_hist_patente.grid(row=0, column=1, padx=4)
        ttk.Label(filtros, text="Modalidad:").grid(row=0, column=2, padx=4)
        self.filtro_hist_modalidad = ttk.Combobox(
            filtros, values=["Todas", "por_minuto", "diaria", "mensual"],
            state="readonly", width=14
        )
        self.filtro_hist_modalidad.set("Todas")
        self.filtro_hist_modalidad.grid(row=0, column=3, padx=4)
        ttk.Label(filtros, text="Desde:").grid(row=1, column=0, padx=4, pady=5)
        self.filtro_hist_desde = ttk.Entry(filtros, width=14)
        self.filtro_hist_desde.grid(row=1, column=1, padx=4, pady=5)
        ttk.Label(filtros, text="Hasta:").grid(row=1, column=2, padx=4)
        self.filtro_hist_hasta = ttk.Entry(filtros, width=14)
        self.filtro_hist_hasta.grid(row=1, column=3, padx=4)
        ttk.Button(filtros, text="Buscar", command=self._actualizar_historial).grid(row=0, column=4, rowspan=2, padx=8)
        ttk.Label(tab, text="Fechas: DD-MM-AAAA (o fecha y hora).", foreground="#4F0052").pack(anchor="w")
        self.tabla_historial = self._crear_tabla(
            tab, ("patente", "modalidad", "ingreso", "salida", "monto", "estado"),
            ("Patente", "Modalidad", "Ingreso", "Salida", "Monto", "Estado")
        )
        self._actualizar_historial()

    def _actualizar_historial(self):
        try:
            desde = self._fecha_filtro(self.filtro_hist_desde.get())
            hasta = self._fecha_filtro(self.filtro_hist_hasta.get(), es_fin=True)
            modalidad = self.filtro_hist_modalidad.get()
            estadias = self.repositorio.buscar_historial_estadias(
                patente=self.filtro_hist_patente.get().strip() or None,
                modalidad=None if modalidad == "Todas" else modalidad,
                fecha_desde=desde, fecha_hasta=hasta
            )
            self._limpiar_tabla(self.tabla_historial)
            for e in estadias:
                self.tabla_historial.insert("", "end", values=(
                    e.vehiculo.patente, e.modalidad,
                    e.fecha_ingreso.strftime("%d-%m-%Y %H:%M:%S"),
                    e.fecha_salida.strftime("%d-%m-%Y %H:%M:%S") if e.fecha_salida else "—",
                    self._formatear_pesos(e.monto_pagado or 0),
                    "Activa" if e.activa else "Finalizada"
                ))
        except ValueError as error:
            messagebox.showerror("Filtro inválido", str(error))
        except Exception as error:
            messagebox.showerror("Error de consulta", str(error))

    def _crear_tab_pagos_recaudacion(self):
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Pagos y recaudación")
        filtros = ttk.LabelFrame(tab, text="Filtros de pagos (por fecha de registro)", padding=8)
        filtros.pack(fill="x")
        ttk.Label(filtros, text="Patente:").grid(row=0, column=0, padx=4)
        self.filtro_pago_patente = ttk.Entry(filtros, width=14)
        self.filtro_pago_patente.grid(row=0, column=1, padx=4)
        ttk.Label(filtros, text="Modalidad:").grid(row=0, column=2, padx=4)
        self.filtro_pago_modalidad = ttk.Combobox(
            filtros, values=["Todas", "por_minuto", "diaria", "mensual"],
            state="readonly", width=14
        )
        self.filtro_pago_modalidad.set("Todas")
        self.filtro_pago_modalidad.grid(row=0, column=3, padx=4)
        ttk.Label(filtros, text="Desde:").grid(row=1, column=0, padx=4, pady=5)
        self.filtro_pago_desde = ttk.Entry(filtros, width=14)
        self.filtro_pago_desde.grid(row=1, column=1, padx=4, pady=5)
        ttk.Label(filtros, text="Hasta:").grid(row=1, column=2, padx=4)
        self.filtro_pago_hasta = ttk.Entry(filtros, width=14)
        self.filtro_pago_hasta.grid(row=1, column=3, padx=4)
        ttk.Button(filtros, text="Buscar", command=self._actualizar_pagos).grid(row=0, column=4, rowspan=2, padx=8)
        ttk.Label(tab, text="Fechas: DD-MM-AAAA (o fecha y hora).", foreground="#4F0052").pack(anchor="w")
        self.label_recaudacion = ttk.Label(tab, text="Recaudación: $0", font=("Segoe UI", 11, "bold"))
        self.label_recaudacion.pack(anchor="w", pady=(8, 0))
        self.label_modalidades = ttk.Label(tab, text="Por modalidad: sin pagos")
        self.label_modalidades.pack(anchor="w")
        self.tabla_pagos = self._crear_tabla(
            tab, ("fecha", "patente", "modalidad", "monto", "concepto"),
            ("Fecha de registro", "Patente", "Modalidad", "Monto", "Concepto"), alturas=8
        )
        self._actualizar_pagos()

    def _actualizar_pagos(self):
        try:
            desde = self._fecha_filtro(self.filtro_pago_desde.get())
            hasta = self._fecha_filtro(self.filtro_pago_hasta.get(), es_fin=True)
            modalidad = self.filtro_pago_modalidad.get()
            pagos = self.repositorio.buscar_pagos(
                patente=self.filtro_pago_patente.get().strip() or None,
                modalidad=None if modalidad == "Todas" else modalidad,
                fecha_desde=desde, fecha_hasta=hasta
            )
            self._limpiar_tabla(self.tabla_pagos)
            for pago in pagos:
                self.tabla_pagos.insert("", "end", values=(
                    pago.fecha_registro.strftime("%d-%m-%Y %H:%M:%S"),
                    pago.vehiculo.patente, pago.modalidad,
                    self._formatear_pesos(pago.monto), pago.concepto
                ))
            total = calcular_total_recaudado(pagos)
            resumen = resumir_recaudacion_por_modalidad(pagos)
            detalle = " | ".join(
                f"{modalidad}: {self._formatear_pesos(monto)}"
                for modalidad, monto in sorted(resumen.items())
            ) or "sin pagos"
            self.label_recaudacion.config(text=f"Recaudación según filtros: {self._formatear_pesos(total)}")
            self.label_modalidades.config(text=f"Por modalidad: {detalle}")
        except ValueError as error:
            messagebox.showerror("Filtro inválido", str(error))
        except Exception as error:
            messagebox.showerror("Error de consulta", str(error))



if __name__ == "__main__":
    inicializar_base_datos()

    repo = EstacionamientoRepository()

    try:
        ventana = tk.Tk()
        gestor = GestorEstacionamiento(repositorio=repo)
        app = InterfazEstacionamiento(ventana, gestor, repo)
        ventana.mainloop()

    finally:
        repo.cerrar()
