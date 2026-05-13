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

class MecanicosPanel(ctk.CTkFrame):
    def __init__(self, master=None):
        super().__init__(master, fg_color="#F0F4F8", corner_radius=0)
        self.pack(fill="both", expand=True)
        self.seleccionado = None
        self.filas = []

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Gestión de Mecánicos",
                     font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
                     text_color="white").pack(side="left", padx=20, pady=10)

        # ── TOOLBAR ──
        toolbar = ctk.CTkFrame(self, fg_color="#E2EAF4", corner_radius=0, height=55)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por nombre...",
                                          width=280, height=35, corner_radius=8)
        self.entry_buscar.pack(side="left", padx=15, pady=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.cargar_mecanicos())

        ctk.CTkButton(toolbar, text="Nuevo",
                      height=35, corner_radius=8, width=120,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.abrir_formulario).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Editar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.editar_mecanico).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Eliminar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#C55A11", hover_color="#922f00",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.eliminar_mecanico).pack(side="left", padx=5)

        # ── TABLA ──
        tabla_frame = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=10)

        headers = ["ID", "Nombre", "Apellido", "Especialidad", "Teléfono", "Activo"]
        widths  = [60, 160, 160, 200, 130, 80]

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
        self.cargar_mecanicos()

    def cargar_mecanicos(self):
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
                "SELECT * FROM mecanico WHERE nombre LIKE %s OR apellido LIKE %s ORDER BY nombre",
                (like, like)
            )
            mecanicos = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for i, m in enumerate(mecanicos):
            color_fila = "#EAF2FB" if i % 2 == 0 else "white"
            fila = ctk.CTkFrame(self.scroll, fg_color=color_fila, height=38, corner_radius=4)
            fila.pack(fill="x", pady=1)
            fila.pack_propagate(False)

            activo = "✅ Sí" if m['activo'] else "❌ No"
            datos = [str(m['id_mecanico']), m['nombre'], m['apellido'],
                     m['especialidad'] or '', m['telefono'] or '', activo]

            for dato, w in zip(datos, self.widths):
                ctk.CTkLabel(fila, text=dato, width=w,
                             font=ctk.CTkFont(family="Arial", size=12),
                             anchor="w").pack(side="left", padx=4)

            fila.bind("<Button-1>", lambda e, f=fila, d=m: self.seleccionar(f, d))
            for widget in fila.winfo_children():
                widget.bind("<Button-1>", lambda e, f=fila, d=m: self.seleccionar(f, d))

            self.filas.append((fila, m))

    def seleccionar(self, fila_frame, datos):
        for i, (f, _) in enumerate(self.filas):
            f.configure(fg_color="#EAF2FB" if i % 2 == 0 else "white")
        fila_frame.configure(fg_color="#BDD7EE")
        self.seleccionado = datos

    def abrir_formulario(self, datos=None):
        FormMecanico(self, datos, self.cargar_mecanicos)

    def editar_mecanico(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un mecánico primero.")
            return
        self.abrir_formulario(self.seleccionado)

    def eliminar_mecanico(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un mecánico primero.")
            return
        nombre = f"{self.seleccionado['nombre']} {self.seleccionado['apellido']}"
        if messagebox.askyesno("Confirmar", f"¿Eliminar al mecánico {nombre}?"):
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM mecanico WHERE id_mecanico=%s",
                               (self.seleccionado['id_mecanico'],))
                conn.commit()
                conn.close()
                self.cargar_mecanicos()
            except Exception as e:
                messagebox.showerror("Error", str(e))


class FormMecanico(ctk.CTkToplevel):
    def __init__(self, master, datos=None, callback=None):
        super().__init__(master)
        self.datos    = datos
        self.callback = callback
        self.title("Nuevo Mecánico" if not datos else "Editar Mecánico")
        self.geometry("460x620")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="Nuevo Mecánico" if not datos else "Editar Mecánico",
                     font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
                     text_color="#1F3864").pack(pady=(25, 15))

        form = ctk.CTkFrame(self, corner_radius=12)
        form.pack(padx=30, fill="x")

        campos = ["Nombre", "Apellido", "Especialidad", "Teléfono"]
        keys   = ["nombre", "apellido", "especialidad", "telefono"]
        self.entries = {}

        for campo, key in zip(campos, keys):
            ctk.CTkLabel(form, text=campo,
                         font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                         anchor="w").pack(padx=20, pady=(12, 2), fill="x")
            entry = ctk.CTkEntry(form, height=38, corner_radius=8, placeholder_text=campo)
            entry.pack(padx=20, fill="x")
            if datos and datos.get(key):
                entry.insert(0, str(datos[key]))
            self.entries[key] = entry

        # Activo switch
        ctk.CTkLabel(form, text="Estado",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.switch_activo = ctk.CTkSwitch(form, text="Activo",
                                            font=ctk.CTkFont(family="Arial", size=13))
        self.switch_activo.pack(padx=20, pady=(0, 15), anchor="w")
        if not datos or datos.get('activo', 1):
            self.switch_activo.select()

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
        nombre   = self.entries['nombre'].get().strip()
        apellido = self.entries['apellido'].get().strip()

        if not nombre or not apellido:
            self.lbl_error.configure(text="Nombre y apellido son obligatorios.")
            return
        activo = 1 if self.switch_activo.get() else 0
        try:
            conn   = conectar()
            cursor = conn.cursor()
            if self.datos:
                cursor.execute(
                    "UPDATE mecanico SET nombre=%s, apellido=%s, especialidad=%s, "
                    "telefono=%s, activo=%s WHERE id_mecanico=%s",
                    (nombre, apellido,
                     self.entries['especialidad'].get().strip(),
                     self.entries['telefono'].get().strip(),
                     activo, self.datos['id_mecanico'])
                )
            else:
                cursor.execute(
                    "INSERT INTO mecanico (nombre, apellido, especialidad, telefono, activo) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (nombre, apellido,
                     self.entries['especialidad'].get().strip(),
                     self.entries['telefono'].get().strip(),
                     activo)
                )
            conn.commit()
            conn.close()
            if self.callback:
                self.callback()
            self.destroy()
        except Exception as e:
            self.lbl_error.configure(text=f"Error: {e}")