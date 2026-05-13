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

class FacturacionPanel(ctk.CTkFrame):
    def __init__(self, master=None):
        super().__init__(master, fg_color="#F0F4F8", corner_radius=0)
        self.pack(fill="both", expand=True)
        self.seleccionado = None
        self.filas = []

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Facturación",
                     font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
                     text_color="white").pack(side="left", padx=20, pady=10)

        # ── TOOLBAR ──
        toolbar = ctk.CTkFrame(self, fg_color="#E2EAF4", corner_radius=0, height=55)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por orden o cliente...",
                                          width=260, height=35, corner_radius=8)
        self.entry_buscar.pack(side="left", padx=15, pady=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.cargar_facturas())

        ctk.CTkButton(toolbar, text="Nueva Factura",
                      height=35, corner_radius=8, width=140,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.nueva_factura).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Ver Detalle",
                      height=35, corner_radius=8, width=120,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.ver_detalle).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Eliminar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#C55A11", hover_color="#922f00",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.eliminar_factura).pack(side="left", padx=5)

        # ── TABLA ──
        tabla_frame = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=10)

        headers = ["ID", "Orden #", "Cliente", "Fecha", "Subtotal", "IVA", "Total", "Método Pago"]
        widths  = [50, 70, 200, 110, 100, 90, 100, 120]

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
        self.cargar_facturas()

    def cargar_facturas(self):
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
                SELECT f.*,
                       CONCAT(c.nombre,' ',c.apellido) AS cliente
                FROM factura f
                JOIN orden_trabajo o ON f.id_orden = o.id_orden
                JOIN vehiculo v      ON o.id_vehiculo = v.id_vehiculo
                JOIN cliente c       ON v.id_cliente = c.id_cliente
                WHERE CONCAT(c.nombre,' ',c.apellido) LIKE %s
                   OR CAST(f.id_orden AS CHAR) LIKE %s
                ORDER BY f.fecha_emision DESC
            """, (like, like))
            facturas = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for i, f in enumerate(facturas):
            color_fila = "#EAF2FB" if i % 2 == 0 else "white"
            fila = ctk.CTkFrame(self.scroll, fg_color=color_fila, height=38, corner_radius=4)
            fila.pack(fill="x", pady=1)
            fila.pack_propagate(False)

            datos = [str(f['id_factura']), str(f['id_orden']), f['cliente'],
                     str(f['fecha_emision']), f"${f['subtotal']:.2f}",
                     f"${f['iva']:.2f}", f"${f['total']:.2f}", f['metodo_pago']]

            for dato, w in zip(datos, self.widths):
                ctk.CTkLabel(fila, text=dato, width=w,
                             font=ctk.CTkFont(family="Arial", size=12),
                             anchor="w").pack(side="left", padx=4)

            fila.bind("<Button-1>", lambda e, fr=fila, d=f: self.seleccionar(fr, d))
            for widget in fila.winfo_children():
                widget.bind("<Button-1>", lambda e, fr=fila, d=f: self.seleccionar(fr, d))

            self.filas.append((fila, f))

    def seleccionar(self, fila_frame, datos):
        for i, (f, _) in enumerate(self.filas):
            f.configure(fg_color="#EAF2FB" if i % 2 == 0 else "white")
        fila_frame.configure(fg_color="#BDD7EE")
        self.seleccionado = datos

    def nueva_factura(self):
        FormFactura(self, self.cargar_facturas)

    def ver_detalle(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una factura primero.")
            return
        DetalleFactura(self, self.seleccionado)

    def eliminar_factura(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una factura primero.")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar la factura #{self.seleccionado['id_factura']}?"):
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM factura WHERE id_factura=%s",
                               (self.seleccionado['id_factura'],))
                conn.commit()
                conn.close()
                self.cargar_facturas()
            except Exception as e:
                messagebox.showerror("Error", str(e))


class FormFactura(ctk.CTkToplevel):
    def __init__(self, master, callback=None):
        super().__init__(master)
        self.callback = callback
        self.title("Nueva Factura")
        self.geometry("500x500")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="Nueva Factura",
                     font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
                     text_color="#1F3864").pack(pady=(25, 15))

        form = ctk.CTkFrame(self, corner_radius=12)
        form.pack(padx=30, fill="x")

        # Orden de trabajo
        ctk.CTkLabel(form, text="Orden de Trabajo",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.ordenes_list = self.obtener_ordenes_sin_factura()
        self.combo_orden = ctk.CTkComboBox(form, values=self.ordenes_list,
                                            height=38, corner_radius=8,
                                            command=self.calcular_total)
        self.combo_orden.pack(padx=20, fill="x")

        # Fecha
        ctk.CTkLabel(form, text="Fecha de Emisión (YYYY-MM-DD)",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.entry_fecha = ctk.CTkEntry(form, height=38, corner_radius=8)
        self.entry_fecha.insert(0, str(date.today()))
        self.entry_fecha.pack(padx=20, fill="x")

        # Método de pago
        ctk.CTkLabel(form, text="Método de Pago",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.combo_pago = ctk.CTkComboBox(form,
            values=['efectivo', 'tarjeta', 'transferencia'],
            height=38, corner_radius=8)
        self.combo_pago.pack(padx=20, fill="x")

        # Resumen de montos
        resumen = ctk.CTkFrame(form, fg_color="#E2EAF4", corner_radius=8)
        resumen.pack(padx=20, pady=(15, 15), fill="x")

        self.lbl_subtotal = ctk.CTkLabel(resumen, text="Subtotal:   $0.00",
                                          font=ctk.CTkFont(family="Arial", size=13),
                                          anchor="w")
        self.lbl_subtotal.pack(padx=15, pady=(8, 2), anchor="w")

        self.lbl_iva = ctk.CTkLabel(resumen, text="IVA (16%):  $0.00",
                                     font=ctk.CTkFont(family="Arial", size=13),
                                     anchor="w")
        self.lbl_iva.pack(padx=15, pady=2, anchor="w")

        self.lbl_total = ctk.CTkLabel(resumen, text="TOTAL:      $0.00",
                                       font=ctk.CTkFont(family="Arial", size=15, weight="bold"),
                                       text_color="#1F3864", anchor="w")
        self.lbl_total.pack(padx=15, pady=(2, 8), anchor="w")

        self.lbl_error = ctk.CTkLabel(self, text="", text_color="#C55A11",
                                       font=ctk.CTkFont(family="Arial", size=12))
        self.lbl_error.pack(pady=(6, 0))

        ctk.CTkButton(self, text="💾  Generar Factura",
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

    def obtener_ordenes_sin_factura(self):
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT o.id_orden, v.placa, v.marca,
                       CONCAT(c.nombre,' ',c.apellido) AS cliente
                FROM orden_trabajo o
                JOIN vehiculo v ON o.id_vehiculo = v.id_vehiculo
                JOIN cliente c  ON v.id_cliente  = c.id_cliente
                WHERE o.id_orden NOT IN (SELECT id_orden FROM factura)
                  AND o.estatus = 'terminado'
                ORDER BY o.id_orden DESC
            """)
            self.ordenes = cursor.fetchall()
            conn.close()
            return [f"{o['id_orden']} - {o['placa']} {o['marca']} — {o['cliente']}"
                    for o in self.ordenes]
        except:
            return []

    def calcular_total(self, valor=None):
        orden_sel = self.combo_orden.get()
        if not orden_sel:
            return
        id_orden = int(orden_sel.split(" - ")[0])
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT SUM(cantidad * precio_aplicado) AS subtotal
                FROM detalle_orden WHERE id_orden = %s
            """, (id_orden,))
            resultado = cursor.fetchone()
            conn.close()
            subtotal = float(resultado['subtotal'] or 0)
            iva      = subtotal * 0.16
            total    = subtotal + iva
            self.lbl_subtotal.configure(text=f"Subtotal:   ${subtotal:.2f}")
            self.lbl_iva.configure(text=f"IVA (16%):  ${iva:.2f}")
            self.lbl_total.configure(text=f"TOTAL:      ${total:.2f}")
            self._subtotal = subtotal
            self._iva      = iva
            self._total    = total
        except Exception as e:
            self.lbl_error.configure(text=f"Error: {e}")

    def guardar(self):
        orden_sel = self.combo_orden.get()
        fecha     = self.entry_fecha.get().strip()
        metodo    = self.combo_pago.get()

        if not orden_sel:
            self.lbl_error.configure(text="Selecciona una orden de trabajo.")
            return
        if not fecha:
            self.lbl_error.configure(text="La fecha es obligatoria.")
            return

        self.calcular_total()
        id_orden = int(orden_sel.split(" - ")[0])

        try:
            conn   = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO factura (id_orden, fecha_emision, subtotal, iva, total, metodo_pago) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (id_orden, fecha,
                 getattr(self, '_subtotal', 0),
                 getattr(self, '_iva', 0),
                 getattr(self, '_total', 0),
                 metodo)
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", f"Factura generada correctamente.\nTotal: ${getattr(self, '_total', 0):.2f}")
            if self.callback:
                self.callback()
            self.destroy()
        except Exception as e:
            self.lbl_error.configure(text=f"Error: {e}")


class DetalleFactura(ctk.CTkToplevel):
    def __init__(self, master, factura):
        super().__init__(master)
        self.title(f"Factura #{factura['id_factura']}")
        self.geometry("580x560")
        self.resizable(False, False)
        self.grab_set()

        # Header
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=f"🧾  Factura #{factura['id_factura']}",
                     font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
                     text_color="white").pack(side="left", padx=20)

        # Info
        info = ctk.CTkFrame(self, corner_radius=10)
        info.pack(padx=20, pady=12, fill="x")

        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT o.id_orden, v.placa, v.marca, v.modelo,
                       CONCAT(c.nombre,' ',c.apellido) AS cliente,
                       CONCAT(m.nombre,' ',m.apellido) AS mecanico
                FROM orden_trabajo o
                JOIN vehiculo v ON o.id_vehiculo = v.id_vehiculo
                JOIN cliente  c ON v.id_cliente  = c.id_cliente
                JOIN mecanico m ON o.id_mecanico = m.id_mecanico
                WHERE o.id_orden = %s
            """, (factura['id_orden'],))
            orden = cursor.fetchone()
            conn.close()
        except:
            orden = {}

        detalles = [
            ("Orden #",        str(factura['id_orden'])),
            ("Cliente",        orden.get('cliente', '—')),
            ("Vehículo",       f"{orden.get('placa','')} {orden.get('marca','')} {orden.get('modelo','')}"),
            ("Mecánico",       orden.get('mecanico', '—')),
            ("Fecha Emisión",  str(factura['fecha_emision'])),
            ("Método de Pago", factura['metodo_pago'].upper()),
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

        # Conceptos
        ctk.CTkLabel(self, text="Conceptos",
                     font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                     text_color="#1F3864").pack(padx=20, anchor="w")

        tabla = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla.pack(padx=20, pady=(5, 5), fill="both", expand=True)

        hrow = ctk.CTkFrame(tabla, fg_color="#1F3864", height=35, corner_radius=6)
        hrow.pack(fill="x", padx=5, pady=(5, 0))
        hrow.pack_propagate(False)
        for h, w in zip(["Tipo", "Concepto", "Cant.", "Precio Unit.", "Subtotal"],
                         [90, 220, 60, 110, 100]):
            ctk.CTkLabel(hrow, text=h, width=w,
                         font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                         text_color="white").pack(side="left", padx=4)

        scroll = ctk.CTkScrollableFrame(tabla, fg_color="white", corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=5, pady=5)

        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT d.*, s.nombre_servicio, r.nombre AS nombre_refaccion
                FROM detalle_orden d
                LEFT JOIN servicio  s ON d.id_servicio  = s.id_servicio
                LEFT JOIN refaccion r ON d.id_refaccion = r.id_refaccion
                WHERE d.id_orden = %s
            """, (factura['id_orden'],))
            conceptos = cursor.fetchall()
            conn.close()

            for i, d in enumerate(conceptos):
                color = "#EAF2FB" if i % 2 == 0 else "white"
                fila = ctk.CTkFrame(scroll, fg_color=color, height=32, corner_radius=4)
                fila.pack(fill="x", pady=1)
                fila.pack_propagate(False)
                tipo     = "Servicio" if d['id_servicio'] else "Refacción"
                concepto = d['nombre_servicio'] or d['nombre_refaccion'] or ''
                subtotal = d['cantidad'] * float(d['precio_aplicado'])
                for txt, w in zip([tipo, concepto, str(d['cantidad']),
                                   f"${float(d['precio_aplicado']):.2f}", f"${subtotal:.2f}"],
                                   [90, 220, 60, 110, 100]):
                    ctk.CTkLabel(fila, text=txt, width=w,
                                 font=ctk.CTkFont(family="Arial", size=12),
                                 anchor="w").pack(side="left", padx=4)
        except Exception as e:
            ctk.CTkLabel(scroll, text=f"Error: {e}").pack()

        # Totales
        totales = ctk.CTkFrame(self, corner_radius=8, fg_color="#E2EAF4")
        totales.pack(padx=20, pady=(5, 10), fill="x")

        for txt in [f"Subtotal:    ${factura['subtotal']:.2f}",
                    f"IVA (16%):  ${factura['iva']:.2f}"]:
            ctk.CTkLabel(totales, text=txt,
                         font=ctk.CTkFont(family="Arial", size=13),
                         anchor="e").pack(padx=20, pady=(6, 0), anchor="e")

        ctk.CTkLabel(totales, text=f"TOTAL:       ${factura['total']:.2f}",
                     font=ctk.CTkFont(family="Arial", size=15, weight="bold"),
                     text_color="#1F3864", anchor="e").pack(padx=20, pady=(2, 8), anchor="e")

        ctk.CTkButton(self, text="Cerrar",
                      height=38, corner_radius=8,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      command=self.destroy).pack(padx=20, pady=(0, 15), fill="x")