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

class ServiciosPanel(ctk.CTkFrame):
    def __init__(self, master=None):
        super().__init__(master, fg_color="#F0F4F8", corner_radius=0)
        self.pack(fill="both", expand=True)
        self.seleccionado = None
        self.filas = []

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Gestión de Servicios",
                     font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
                     text_color="white").pack(side="left", padx=20, pady=10)

        # ── TOOLBAR ──
        toolbar = ctk.CTkFrame(self, fg_color="#E2EAF4", corner_radius=0, height=55)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por nombre o código QR...",
                                          width=280, height=35, corner_radius=8)
        self.entry_buscar.pack(side="left", padx=15, pady=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.cargar_servicios())

        ctk.CTkButton(toolbar, text="Nuevo",
                      height=35, corner_radius=8, width=120,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.abrir_formulario).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Editar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.editar_servicio).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Eliminar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#C55A11", hover_color="#922f00",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.eliminar_servicio).pack(side="left", padx=5)

        # ── TABLA ──
        tabla_frame = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=10)

        headers = ["ID", "Nombre del Servicio", "Descripción", "Precio", "Código QR"]
        widths  = [60, 220, 280, 100, 120]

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
        self.cargar_servicios()

    def cargar_servicios(self):
        for widget in self.scroll.winfo_children():
            widget.destroy()
        self.filas = []
        self.seleccionado = None

        buscar = self.entry_buscar.get().strip()
        try:
            conn = conectar()
            cursor = conn.cursor(dictionary=True)
            like = f"%{buscar}%"
            cursor.execute(
                "SELECT * FROM servicio WHERE nombre_servicio LIKE %s OR codigo_qr LIKE %s ORDER BY nombre_servicio",
                (like, like)
            )
            servicios = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for i, s in enumerate(servicios):
            color_fila = "#EAF2FB" if i % 2 == 0 else "white"
            fila = ctk.CTkFrame(self.scroll, fg_color=color_fila, height=38, corner_radius=4)
            fila.pack(fill="x", pady=1)
            fila.pack_propagate(False)

            datos = [str(s['id_servicio']), s['nombre_servicio'],
                     s['descripcion'] or '', f"${s['precio']:.2f}",
                     s['codigo_qr'] or '']

            for dato, w in zip(datos, self.widths):
                ctk.CTkLabel(fila, text=dato, width=w,
                             font=ctk.CTkFont(family="Arial", size=12),
                             anchor="w").pack(side="left", padx=4)

            fila.bind("<Button-1>", lambda e, f=fila, d=s: self.seleccionar(f, d))
            for widget in fila.winfo_children():
                widget.bind("<Button-1>", lambda e, f=fila, d=s: self.seleccionar(f, d))

            self.filas.append((fila, s))

    def seleccionar(self, fila_frame, datos):
        for i, (f, _) in enumerate(self.filas):
            f.configure(fg_color="#EAF2FB" if i % 2 == 0 else "white")
        fila_frame.configure(fg_color="#BDD7EE")
        self.seleccionado = datos

    def abrir_formulario(self, datos=None):
        FormServicio(self, datos, self.cargar_servicios)

    def editar_servicio(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un servicio primero.")
            return
        self.abrir_formulario(self.seleccionado)

    def eliminar_servicio(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un servicio primero.")
            return
        nombre = self.seleccionado['nombre_servicio']
        if messagebox.askyesno("Confirmar", f"¿Eliminar el servicio '{nombre}'?"):
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM servicio WHERE id_servicio=%s",
                               (self.seleccionado['id_servicio'],))
                conn.commit()
                conn.close()
                self.cargar_servicios()
            except Exception as e:
                messagebox.showerror("Error", str(e))


class FormServicio(ctk.CTkToplevel):
    def __init__(self, master, datos=None, callback=None):
        super().__init__(master)
        self.datos    = datos
        self.callback = callback
        self.title("Nuevo Servicio" if not datos else "Editar Servicio")
        self.geometry("460x440")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="Nuevo Servicio" if not datos else "Editar Servicio",
                     font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
                     text_color="#1F3864").pack(pady=(25, 15))

        form = ctk.CTkFrame(self, corner_radius=12)
        form.pack(padx=30, fill="x")

        campos = ["Nombre del Servicio", "Descripción", "Precio", "Código QR"]
        keys   = ["nombre_servicio", "descripcion", "precio", "codigo_qr"]
        self.entries = {}

        for campo, key in zip(campos, keys):
            ctk.CTkLabel(form, text=campo,
                         font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                         anchor="w").pack(padx=20, pady=(12, 2), fill="x")
            entry = ctk.CTkEntry(form, height=38, corner_radius=8, placeholder_text=campo)
            entry.pack(padx=20, fill="x")
            if datos and datos.get(key) is not None:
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

    def guardar(self):
        nombre = self.entries['nombre_servicio'].get().strip()
        precio = self.entries['precio'].get().strip()

        if not nombre:
            self.lbl_error.configure(text="El nombre del servicio es obligatorio.")
            return
        try:
            precio_val = float(precio) if precio else 0.0
        except ValueError:
            self.lbl_error.configure(text="El precio debe ser un número.")
            return

        try:
            conn   = conectar()
            cursor = conn.cursor()
            if self.datos:
                cursor.execute(
                    "UPDATE servicio SET nombre_servicio=%s, descripcion=%s, "
                    "precio=%s, codigo_qr=%s WHERE id_servicio=%s",
                    (nombre,
                     self.entries['descripcion'].get().strip(),
                     precio_val,
                     self.entries['codigo_qr'].get().strip(),
                     self.datos['id_servicio'])
                )
            else:
                cursor.execute(
                    "INSERT INTO servicio (nombre_servicio, descripcion, precio, codigo_qr) "
                    "VALUES (%s, %s, %s, %s)",
                    (nombre,
                     self.entries['descripcion'].get().strip(),
                     precio_val,
                     self.entries['codigo_qr'].get().strip())
                )
            conn.commit()
            conn.close()
            if self.callback:
                self.callback()
            self.destroy()
        except Exception as e:
            self.lbl_error.configure(text=f"Error: {e}")