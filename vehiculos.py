import customtkinter as ctk
import mysql.connector
from tkinter import messagebox

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'A7Padilla52',
    'database': 'simtam_db'
}

def conectar():
    return mysql.connector.connect(**DB_CONFIG)

class VehiculosPanel(ctk.CTkFrame):
    def __init__(self, master=None):
        super().__init__(master, fg_color="#F0F4F8", corner_radius=0)
        self.pack(fill="both", expand=True)
        self.seleccionado = None
        self.filas = []

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Gestión de Vehículos",
                     font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
                     text_color="white").pack(side="left", padx=20, pady=10)

        # ── TOOLBAR ──
        toolbar = ctk.CTkFrame(self, fg_color="#E2EAF4", corner_radius=0, height=55)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por placa o marca...",
                                          width=280, height=35, corner_radius=8)
        self.entry_buscar.pack(side="left", padx=15, pady=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.cargar_vehiculos())

        ctk.CTkButton(toolbar, text="Nuevo",
                      height=35, corner_radius=8, width=120,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.abrir_formulario).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Editar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.editar_vehiculo).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Eliminar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#C55A11", hover_color="#922f00",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.eliminar_vehiculo).pack(side="left", padx=5)

        # ── TABLA ──
        tabla_frame = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=10)

        headers = ["ID", "Cliente", "Marca", "Modelo", "Año", "Placa", "Color"]
        widths  = [50, 200, 130, 130, 70, 110, 100]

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
        self.cargar_vehiculos()

    def cargar_vehiculos(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()
        self.filas = []
        self.seleccionado = None

        buscar = self.entry_buscar.get().strip()
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT v.*, CONCAT(c.nombre, ' ', c.apellido) AS cliente
                FROM vehiculo v
                JOIN cliente c ON v.id_cliente = c.id_cliente
                WHERE v.placa LIKE %s OR v.marca LIKE %s OR v.modelo LIKE %s
                ORDER BY v.marca
            """
            like = f"%{buscar}%"
            cursor.execute(query, (like, like, like))
            vehiculos = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for i, v in enumerate(vehiculos):
            color_fila = "#EAF2FB" if i % 2 == 0 else "white"
            fila = ctk.CTkFrame(self.scroll, fg_color=color_fila, height=38, corner_radius=4)
            fila.pack(fill="x", pady=1)
            fila.pack_propagate(False)

            datos = [str(v['id_vehiculo']), v['cliente'], v['marca'],
                     v['modelo'], str(v['anio']), v['placa'], v['color'] or '']

            for dato, w in zip(datos, self.widths):
                ctk.CTkLabel(fila, text=dato, width=w,
                             font=ctk.CTkFont(family="Arial", size=12),
                             anchor="w").pack(side="left", padx=4)

            fila.bind("<Button-1>", lambda e, f=fila, d=v: self.seleccionar(f, d))
            for widget in fila.winfo_children():
                widget.bind("<Button-1>", lambda e, f=fila, d=v: self.seleccionar(f, d))

            self.filas.append((fila, v))

    def seleccionar(self, fila_frame, datos):
        for i, (f, _) in enumerate(self.filas):
            f.configure(fg_color="#EAF2FB" if i % 2 == 0 else "white")
        fila_frame.configure(fg_color="#BDD7EE")
        self.seleccionado = datos

    def abrir_formulario(self, datos=None):
        FormVehiculo(self, datos, self.cargar_vehiculos)

    def editar_vehiculo(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un vehículo primero.")
            return
        self.abrir_formulario(self.seleccionado)

    def eliminar_vehiculo(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un vehículo primero.")
            return
        placa = self.seleccionado['placa']
        if messagebox.askyesno("Confirmar", f"¿Eliminar el vehículo con placa {placa}?"):
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM vehiculo WHERE id_vehiculo=%s",
                               (self.seleccionado['id_vehiculo'],))
                conn.commit()
                conn.close()
                self.cargar_vehiculos()
            except Exception as e:
                messagebox.showerror("Error", str(e))


class FormVehiculo(ctk.CTkToplevel):
    def __init__(self, master, datos=None, callback=None):
        super().__init__(master)
        self.datos    = datos
        self.callback = callback
        self.clientes = []
        self.title("Nuevo Vehículo" if not datos else "Editar Vehículo")
        self.geometry("480x760")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="Nuevo Vehículo" if not datos else "Editar Vehículo",
                     font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
                     text_color="#1F3864").pack(pady=(25, 15))

        form = ctk.CTkFrame(self, corner_radius=12)
        form.pack(padx=30, fill="x")

        # Cliente (dropdown)
        ctk.CTkLabel(form, text="Cliente Propietario",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.clientes_nombres = self.obtener_clientes()
        self.combo_cliente = ctk.CTkComboBox(form, values=self.clientes_nombres,
                                              height=38, corner_radius=8, width=340)
        self.combo_cliente.pack(padx=20, fill="x")
        if datos:
            cliente_str = next((n for n in self.clientes_nombres
                                if str(datos.get('id_cliente', '')) in n), '')
            if cliente_str:
                self.combo_cliente.set(cliente_str)

        # Campos de texto
        campos = ["Marca", "Modelo", "Año", "Placa", "Color", "VIN"]
        keys   = ["marca", "modelo", "anio", "placa", "color", "vin"]
        self.entries = {}

        for campo, key in zip(campos, keys):
            ctk.CTkLabel(form, text=campo,
                         font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                         anchor="w").pack(padx=20, pady=(10, 2), fill="x")
            entry = ctk.CTkEntry(form, height=36, corner_radius=8, placeholder_text=campo)
            entry.pack(padx=20, fill="x")
            if datos and datos.get(key):
                entry.insert(0, str(datos[key]))
            self.entries[key] = entry

        self.lbl_error = ctk.CTkLabel(self, text="", text_color="#C55A11",
                                       font=ctk.CTkFont(family="Arial", size=12))
        self.lbl_error.pack(pady=(8, 0))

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

    def obtener_clientes(self):
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id_cliente, nombre, apellido FROM cliente ORDER BY nombre")
            self.clientes = cursor.fetchall()
            conn.close()
            return [f"{c['id_cliente']} - {c['nombre']} {c['apellido']}" for c in self.clientes]
        except:
            return []

    def guardar(self):
        marca  = self.entries['marca'].get().strip()
        modelo = self.entries['modelo'].get().strip()
        anio   = self.entries['anio'].get().strip()
        placa  = self.entries['placa'].get().strip()

        if not marca or not modelo or not anio or not placa:
            self.lbl_error.configure(text="Marca, modelo, año y placa son obligatorios.")
            return

        cliente_sel = self.combo_cliente.get()
        if not cliente_sel:
            self.lbl_error.configure(text="Selecciona un cliente propietario.")
            return

        id_cliente = int(cliente_sel.split(" - ")[0])

        try:
            conn   = conectar()
            cursor = conn.cursor()
            if self.datos:
                cursor.execute(
                    "UPDATE vehiculo SET id_cliente=%s, marca=%s, modelo=%s, anio=%s, "
                    "placa=%s, color=%s, vin=%s WHERE id_vehiculo=%s",
                    (id_cliente, marca, modelo, anio,
                     placa,
                     self.entries['color'].get().strip(),
                     self.entries['vin'].get().strip(),
                     self.datos['id_vehiculo'])
                )
            else:
                cursor.execute(
                    "INSERT INTO vehiculo (id_cliente, marca, modelo, anio, placa, color, vin) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (id_cliente, marca, modelo, anio,
                     placa,
                     self.entries['color'].get().strip(),
                     self.entries['vin'].get().strip())
                )
            conn.commit()
            conn.close()
            if self.callback:
                self.callback()
            self.destroy()
        except Exception as e:
            self.lbl_error.configure(text=f"Error: {e}")