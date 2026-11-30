import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from logica_p.logica import GestorEstacionamiento
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from logica_p.logica import GestorEstacionamiento


class InterfazEstacionamiento:
    def __init__(self, root: tk.Tk, gestor: GestorEstacionamiento):
        self.root = root
        self.gestor = gestor

        self.root.title("Sistema de Gestión de Estacionamiento")
        self.root.geometry("620x460")
        self.root.resizable(False, False)

        self._construir_interfaz()

    def _construir_interfaz(self):
        # Encabezado con tarifas vigentes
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

        # Contenedor de pestañas (aquí Camila podrá agregar sus pestañas de consultas y reportes)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self._crear_tab_vehiculos()
        self._crear_tab_ingresos()
        self._crear_tab_salidas()
        self._crear_tab_suscripciones()

    def __init__(self, root: tk.Tk, gestor: GestorEstacionamiento):
        self.root = root
        self.gestor = gestor

        self.root.title("Sistema de Gestión de Estacionamiento")
        self.root.geometry("620x460")
        self.root.resizable(False, False)

        self._configurar_estilos()  # <--- Agrega esta línea
        self._construir_interfaz()

    def _configurar_estilos(self):
        color_fondo = "#C7A1D6"     # Color principal de fondo
        color_pestana = "#7B69CC"   # Color de las pestañas inactivas

        self.root.configure(bg="#7537CA")

        estilo = ttk.Style()
        estilo.theme_use("clam")  # Necesario para que ttk respete los colores personalizados

        estilo.configure("TFrame", background="#D7A5E7")
        estilo.configure("TLabel", background="#D7A5E7")
        estilo.configure("TLabelframe", background="#B286EC")
        estilo.configure("TLabelframe.Label", background="#B286EC")
        estilo.configure("TNotebook", background="#B286EC")
        estilo.configure("TNotebook.Tab", background="#A174DB")
        estilo.map("TNotebook.Tab", background=[("selected", "#D7A5E7")])
        estilo.configure( "TButton", background="#4F2DE2", foreground="#FFFFFF", padding=(10, 6))
        estilo.map("TButton", background=[
        ("active", "#391DD8"),  # Color al pasar el mouse por encima
        ("pressed", "#1E40AF")  # Color mientras se hace clic
    ]
)

    # ==========================================
    # UTILIDADES DE INTERFAZ
    # ==========================================

    def _parsear_fecha_opcional(self, texto: str) -> datetime | None:
        texto = texto.strip()
        if not texto:
            return None

        for formato in ("%d-%m-%Y %S:%M:%H", "%d-%m-%Y %M:%H"):
            try:
                return datetime.strptime(texto, formato)
            except ValueError:
                continue

        raise ValueError(
            "Formato de fecha inválido. Use 'DD-MM-AAAA MM:HH' o 'DD-MM-AAAA SS:MM:HH' "
            "(o déjelo vacío para usar la fecha y hora actual)."
        )

    def _formatear_duracion(self, duracion) -> str:
        total_segundos = int(duracion.total_seconds())
        horas, resto = divmod(total_segundos, 3600)
        minutos, segundos = divmod(resto, 60)
        return f"{horas} h {minutos} min {segundos} s"

    def _formatear_pesos(self, monto: int) -> str:
        return f"${monto:,}".replace(",", ".")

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
            text="Formato: DD-MM-AAAA SS:MM:HH (vacío = ahora).\n"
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
            messagebox.showinfo(
                "Ingreso registrado",
                f"Patente: {estadia.patente}\n"
                f"Hora de ingreso: {estadia.fecha_ingreso.strftime('%d-%m-%Y %S:%M:%H')}\n"
                f"Modalidad asignada: {estadia.modalidad.nombre}"
            )
            self.entry_ing_patente.delete(0, tk.END)
            self.entry_ing_fecha.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al registrar ingreso", str(error))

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
            text="Formato: DD-MM-AAAA SS:MM:HH (vacío = ahora).",
            foreground="#4F0052",
            font=("Segoe UI", 8)
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(2, 12))

        ttk.Button(
            tab,
            text="Registrar Salida y Cobrar",
            command=self._accion_registrar_salida
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)

        # Panel para mostrar el resumen del último cobro en pantalla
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
            messagebox.showinfo("Salida registrada", resumen)

            self.entry_sal_patente.delete(0, tk.END)
            self.entry_sal_fecha.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al registrar salida", str(error))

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
            text=f"Formato: DD-MM-AAAA SS:MM:HH (vacío = ahora).\n"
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
            messagebox.showinfo(
                "Suscripción contratada",
                f"Patente: {suscripcion.patente}\n"
                f"Inicio: {suscripcion.fecha_inicio.strftime('%d-%m-%Y %S:%M:%H')}\n"
                f"Término (exclusivo): {suscripcion.fecha_fin.strftime('%d-%m-%Y %S:%M:%H')}\n"
                f"Pago registrado: {self._formatear_pesos(pago.monto)}"
            )
            self.entry_sub_patente.delete(0, tk.END)
            self.entry_sub_fecha.delete(0, tk.END)
        except ValueError as error:
            messagebox.showerror("Error al contratar suscripción", str(error))


if __name__ == "__main__":
    ventana = tk.Tk()
    gestor = GestorEstacionamiento()
    app = InterfazEstacionamiento(ventana, gestor)
    ventana.mainloop()