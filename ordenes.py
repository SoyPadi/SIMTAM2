import customtkinter as ctk
import mysql.connector
from tkinter import messagebox
from datetime import date

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'A7Padilla52',
    'database': 'simtam_db'
}

def conectar():
    return mysql.connector.connect(**DB_CONFIG)

class OrdenesPanel(ctk.CTkFrame):
    def __init__(self, master=None):
        super().__init__(master, fg_color="#F0F4F8", corner_radius=0)
        self.pack(fill="both", expand=True)
        self.seleccionado = None
        self.filas = []

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Órdenes de Trabajo",
                     font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
                     text_color="white").pack(side="left", padx=20, pady=10)

        # ── TOOLBAR ──
        toolbar = ctk.CTkFrame(self, fg_color="#E2EAF4", corner_radius=0, height=55)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por placa o mecánico...",
                                          width=260, height=35, corner_radius=8)
        self.entry_buscar.pack(side="left", padx=15, pady=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.cargar_ordenes())

        ctk.CTkButton(toolbar, text="Nueva Orden",
                      height=35, corner_radius=8, width=130,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.abrir_formulario).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Ver Detalle",
                      height=35, corner_radius=8, width=120,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.ver_detalle).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Editar",
                      height=35, corner_radius=8, width=100,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.editar_orden).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Eliminar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#C55A11", hover_color="#922f00",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.eliminar_orden).pack(side="left", padx=5)

        # ── TABLA ──
        tabla_frame = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=10)

        headers = ["ID", "Vehículo", "Cliente", "Mecánico", "Fecha Entrada", "Estatus", "Diagnóstico"]
        widths  = [50, 120, 160, 150, 110, 110, 220]

        header_row = ctk.CTkFrame(tabla_frame, fg_color="#1F3864", height=40, corner_radius=6)
        header_row.pack(fill="x", padx=5, pady=(5, 0))
        header_row.pack_propagate(False)
        for h, w in zip(headers, widths):
            ctk.CTkLabel(header_row, text=h, width=w,
                         font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                         text_color="white").pack(side="left", padx=4)

        self.scroll = ctk.CTkScrollableFrame(tabla_frame, fg_color="white", corner_radius=0)
        self.scroll.pack(fill="both", expand=True, padx=5, pady=5)
        self.widths = widths
        self.cargar_ordenes()

    def cargar_ordenes(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()
        self.filas = []
        self.seleccionado = None

        buscar = self.entry_buscar.get().strip()
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            like = f"%{buscar}%"
            cursor.execute("""
                SELECT o.*,
                       v.placa, v.marca, v.modelo,
                       CONCAT(c.nombre,' ',c.apellido) AS cliente,
                       CONCAT(m.nombre,' ',m.apellido) AS mecanico
                FROM orden_trabajo o
                JOIN vehiculo v  ON o.id_vehiculo = v.id_vehiculo
                JOIN cliente  c  ON v.id_cliente  = c.id_cliente
                JOIN mecanico m  ON o.id_mecanico = m.id_mecanico
                WHERE v.placa LIKE %s OR m.nombre LIKE %s OR m.apellido LIKE %s
                ORDER BY o.fecha_entrada DESC
            """, (like, like, like))
            ordenes = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        colores_estatus = {
            'pendiente':   '#FFF3CD',
            'en_proceso':  '#D1ECF1',
            'terminado':   '#D4EDDA',
            'entregado':   '#E2EAF4',
            'cancelado':   '#F8D7DA',
        }

        for i, o in enumerate(ordenes):
            color_fila = "#EAF2FB" if i % 2 == 0 else "white"
            fila = ctk.CTkFrame(self.scroll, fg_color=color_fila, height=38, corner_radius=4)
            fila.pack(fill="x", pady=1)
            fila.pack_propagate(False)

            vehiculo_str = f"{o['placa']} {o['marca']}"
            datos = [str(o['id_orden']), vehiculo_str, o['cliente'],
                     o['mecanico'], str(o['fecha_entrada']),
                     o['estatus'], o['diagnostico'] or '']

            for dato, w in zip(datos, self.widths):
                ctk.CTkLabel(fila, text=dato, width=w,
                             font=ctk.CTkFont(family="Arial", size=12),
                             anchor="w").pack(side="left", padx=4)

            fila.bind("<Button-1>", lambda e, f=fila, d=o: self.seleccionar(f, d))
            for widget in fila.winfo_children():
                widget.bind("<Button-1>", lambda e, f=fila, d=o: self.seleccionar(f, d))

            self.filas.append((fila, o))

    def seleccionar(self, fila_frame, datos):
        for i, (f, _) in enumerate(self.filas):
            f.configure(fg_color="#EAF2FB" if i % 2 == 0 else "white")
        fila_frame.configure(fg_color="#BDD7EE")
        self.seleccionado = datos

    def abrir_formulario(self, datos=None):
        FormOrden(self, datos, self.cargar_ordenes)

    def editar_orden(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una orden primero.")
            return
        self.abrir_formulario(self.seleccionado)

    def ver_detalle(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una orden primero.")
            return
        DetalleOrden(self, self.seleccionado)

    def eliminar_orden(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una orden primero.")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar la orden #{self.seleccionado['id_orden']}?"):
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM orden_trabajo WHERE id_orden=%s",
                               (self.seleccionado['id_orden'],))
                conn.commit()
                conn.close()
                self.cargar_ordenes()
            except Exception as e:
                messagebox.showerror("Error", str(e))


class FormOrden(ctk.CTkToplevel):
    def __init__(self, master, datos=None, callback=None):
        super().__init__(master)
        self.datos    = datos
        self.callback = callback
        self.title("Nueva Orden" if not datos else "Editar Orden")
        self.geometry("520x630")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="Nueva Orden de Trabajo" if not datos else "Editar Orden",
                     font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
                     text_color="#1F3864").pack(pady=(20, 12))

        form = ctk.CTkFrame(self, corner_radius=12)
        form.pack(padx=30, fill="x")

        # Vehículo
        ctk.CTkLabel(form, text="Vehículo (Placa)",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.vehiculos_list = self.obtener_vehiculos()
        self.combo_vehiculo = ctk.CTkComboBox(form, values=self.vehiculos_list,
                                               height=38, corner_radius=8)
        self.combo_vehiculo.pack(padx=20, fill="x")
        if datos:
            v = next((x for x in self.vehiculos_list if str(datos['id_vehiculo']) in x), '')
            if v: self.combo_vehiculo.set(v)

        # Mecánico
        ctk.CTkLabel(form, text="Mecánico",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.mecanicos_list = self.obtener_mecanicos()
        self.combo_mecanico = ctk.CTkComboBox(form, values=self.mecanicos_list,
                                               height=38, corner_radius=8)
        self.combo_mecanico.pack(padx=20, fill="x")
        if datos:
            m = next((x for x in self.mecanicos_list if str(datos['id_mecanico']) in x), '')
            if m: self.combo_mecanico.set(m)

        # Fecha entrada
        ctk.CTkLabel(form, text="Fecha de Entrada (YYYY-MM-DD)",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.entry_fecha = ctk.CTkEntry(form, height=38, corner_radius=8)
        self.entry_fecha.pack(padx=20, fill="x")
        self.entry_fecha.insert(0, str(datos['fecha_entrada']) if datos else str(date.today()))

        # Estatus
        ctk.CTkLabel(form, text="Estatus",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.combo_estatus = ctk.CTkComboBox(form,
            values=['pendiente', 'en_proceso', 'terminado', 'entregado', 'cancelado'],
            height=38, corner_radius=8)
        self.combo_estatus.pack(padx=20, fill="x")
        if datos: self.combo_estatus.set(datos['estatus'])

        # Diagnóstico
        ctk.CTkLabel(form, text="Diagnóstico",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.entry_diag = ctk.CTkEntry(form, height=38, corner_radius=8,
                                        placeholder_text="Descripción del problema")
        self.entry_diag.pack(padx=20, pady=(0, 15), fill="x")
        if datos and datos.get('diagnostico'):
            self.entry_diag.insert(0, datos['diagnostico'])

        self.lbl_error = ctk.CTkLabel(self, text="", text_color="#C55A11",
                                       font=ctk.CTkFont(family="Arial", size=12))
        self.lbl_error.pack(pady=(6, 0))

        ctk.CTkButton(self, text="💾  Guardar",
                      height=44, corner_radius=8,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                      command=self.guardar).pack(padx=30, pady=(8, 5), fill="x")

        ctk.CTkButton(self, text="Cancelar",
                      height=36, corner_radius=8,
                      fg_color="transparent", hover_color="#F0F4F8",
                      text_color="gray",
                      font=ctk.CTkFont(family="Arial", size=13),
                      command=self.destroy).pack(padx=30, fill="x")

    def obtener_vehiculos(self):
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT v.id_vehiculo, v.placa, v.marca, v.modelo,
                       CONCAT(c.nombre,' ',c.apellido) AS cliente
                FROM vehiculo v JOIN cliente c ON v.id_cliente=c.id_cliente
                ORDER BY v.placa
            """)
            self.vehiculos = cursor.fetchall()
            conn.close()
            return [f"{v['id_vehiculo']} - {v['placa']} ({v['marca']} {v['modelo']}) — {v['cliente']}"
                    for v in self.vehiculos]
        except:
            return []

    def obtener_mecanicos(self):
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM mecanico WHERE activo=1 ORDER BY nombre")
            self.mecanicos = cursor.fetchall()
            conn.close()
            return [f"{m['id_mecanico']} - {m['nombre']} {m['apellido']}" for m in self.mecanicos]
        except:
            return []

    def guardar(self):
        vehiculo_sel = self.combo_vehiculo.get()
        mecanico_sel = self.combo_mecanico.get()
        fecha        = self.entry_fecha.get().strip()
        estatus      = self.combo_estatus.get()
        diagnostico  = self.entry_diag.get().strip()

        if not vehiculo_sel or not mecanico_sel or not fecha:
            self.lbl_error.configure(text="Vehículo, mecánico y fecha son obligatorios.")
            return

        id_vehiculo = int(vehiculo_sel.split(" - ")[0])
        id_mecanico = int(mecanico_sel.split(" - ")[0])

        try:
            conn   = conectar()
            cursor = conn.cursor()
            if self.datos:
                cursor.execute(
                    "UPDATE orden_trabajo SET id_vehiculo=%s, id_mecanico=%s, "
                    "fecha_entrada=%s, estatus=%s, diagnostico=%s WHERE id_orden=%s",
                    (id_vehiculo, id_mecanico, fecha, estatus, diagnostico,
                     self.datos['id_orden'])
                )
            else:
                cursor.execute(
                    "INSERT INTO orden_trabajo (id_vehiculo, id_mecanico, fecha_entrada, estatus, diagnostico) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (id_vehiculo, id_mecanico, fecha, estatus, diagnostico)
                )
            conn.commit()
            conn.close()
            if self.callback:
                self.callback()
            self.destroy()
        except Exception as e:
            self.lbl_error.configure(text=f"Error: {e}")


class DetalleOrden(ctk.CTkToplevel):
    def __init__(self, master, orden):
        super().__init__(master)
        self.orden = orden
        self.title(f"Detalle — Orden #{orden['id_orden']}")
        self.geometry("600x600")
        self.resizable(False, False)
        self.grab_set()

        # Header
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=f"📋 Orden de Trabajo #{orden['id_orden']}",
                     font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
                     text_color="white").pack(side="left", padx=20)

        # Info general
        info = ctk.CTkFrame(self, corner_radius=10)
        info.pack(padx=20, pady=12, fill="x")

        detalles = [
            ("Vehículo",       f"{orden['placa']} — {orden['marca']} {orden['modelo']}"),
            ("Cliente",        orden['cliente']),
            ("Mecánico",       orden['mecanico']),
            ("Fecha entrada",  str(orden['fecha_entrada'])),
            ("Estatus",        orden['estatus'].upper()),
            ("Diagnóstico",    orden['diagnostico'] or '—'),
        ]

        for label, valor in detalles:
            fila = ctk.CTkFrame(info, fg_color="transparent")
            fila.pack(fill="x", padx=15, pady=3)
            ctk.CTkLabel(fila, text=f"{label}:", width=130,
                         font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                         anchor="w", text_color="#1F3864").pack(side="left")
            ctk.CTkLabel(fila, text=valor,
                         font=ctk.CTkFont(family="Arial", size=13),
                         anchor="w").pack(side="left")

        # Detalle de servicios y refacciones
        ctk.CTkLabel(self, text="Servicios y Refacciones",
                     font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                     text_color="#1F3864").pack(padx=20, anchor="w")

        tabla = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla.pack(padx=20, pady=(5, 10), fill="both", expand=True)

        hrow = ctk.CTkFrame(tabla, fg_color="#1F3864", height=35, corner_radius=6)
        hrow.pack(fill="x", padx=5, pady=(5, 0))
        hrow.pack_propagate(False)
        for h, w in zip(["Tipo", "Concepto", "Cantidad", "Precio"], [100, 250, 90, 100]):
            ctk.CTkLabel(hrow, text=h, width=w,
                         font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                         text_color="white").pack(side="left", padx=4)

        scroll = ctk.CTkScrollableFrame(tabla, fg_color="white", corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=5, pady=5)

        total = 0.0
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT d.*,
                       s.nombre_servicio,
                       r.nombre AS nombre_refaccion
                FROM detalle_orden d
                LEFT JOIN servicio  s ON d.id_servicio  = s.id_servicio
                LEFT JOIN refaccion r ON d.id_refaccion = r.id_refaccion
                WHERE d.id_orden = %s
            """, (orden['id_orden'],))
            detalles_bd = cursor.fetchall()
            conn.close()

            for i, d in enumerate(detalles_bd):
                color = "#EAF2FB" if i % 2 == 0 else "white"
                fila = ctk.CTkFrame(scroll, fg_color=color, height=32, corner_radius=4)
                fila.pack(fill="x", pady=1)
                fila.pack_propagate(False)
                tipo    = "Servicio" if d['id_servicio'] else "Refacción"
                concepto = d['nombre_servicio'] or d['nombre_refaccion'] or ''
                subtotal = d['cantidad'] * float(d['precio_aplicado'])
                total   += subtotal
                for txt, w in zip([tipo, concepto, str(d['cantidad']), f"${subtotal:.2f}"],
                                   [100, 250, 90, 100]):
                    ctk.CTkLabel(fila, text=txt, width=w,
                                 font=ctk.CTkFont(family="Arial", size=12),
                                 anchor="w").pack(side="left", padx=4)
        except Exception as e:
            ctk.CTkLabel(scroll, text=f"Error: {e}").pack()

        ctk.CTkLabel(self, text=f"Total estimado:  ${total:.2f}",
                     font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                     text_color="#1F3864").pack(anchor="e", padx=25, pady=(0, 10))

        ctk.CTkButton(self, text="Cerrar",
                      height=38, corner_radius=8,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      command=self.destroy).pack(padx=20, pady=(0, 15), fill="x")