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

class RefaccionesPanel(ctk.CTkFrame):
    def __init__(self, master=None):
        super().__init__(master, fg_color="#F0F4F8", corner_radius=0)
        self.pack(fill="both", expand=True)
        self.seleccionado = None
        self.filas = []

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Gestión de Refacciones",
                     font=ctk.CTkFont(family="Arial", size=18, weight="bold"),
                     text_color="white").pack(side="left", padx=20, pady=10)

        # ── TOOLBAR ──
        toolbar = ctk.CTkFrame(self, fg_color="#E2EAF4", corner_radius=0, height=55)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.entry_buscar = ctk.CTkEntry(toolbar, placeholder_text="Buscar por nombre o código...",
                                          width=280, height=35, corner_radius=8)
        self.entry_buscar.pack(side="left", padx=15, pady=10)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.cargar_refacciones())

        ctk.CTkButton(toolbar, text="Nuevo",
                      height=35, corner_radius=8, width=120,
                      fg_color="#1F3864", hover_color="#2E75B6",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.abrir_formulario).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Editar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.editar_refaccion).pack(side="left", padx=5)

        ctk.CTkButton(toolbar, text="Eliminar",
                      height=35, corner_radius=8, width=110,
                      fg_color="#C55A11", hover_color="#922f00",
                      font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                      command=self.eliminar_refaccion).pack(side="left", padx=5)

        # ── TABLA ──
        tabla_frame = ctk.CTkFrame(self, corner_radius=8, fg_color="white")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=10)

        headers = ["ID", "Nombre", "Marca", "Código Barras", "Precio", "Stock"]
        widths  = [60, 200, 130, 160, 100, 80]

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
        self.cargar_refacciones()

    def cargar_refacciones(self):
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
                "SELECT * FROM refaccion WHERE nombre LIKE %s OR codigo_barras LIKE %s OR marca LIKE %s ORDER BY nombre",
                (like, like, like)
            )
            refacciones = cursor.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for i, r in enumerate(refacciones):
            color_fila = "#EAF2FB" if i % 2 == 0 else "white"
            fila = ctk.CTkFrame(self.scroll, fg_color=color_fila, height=38, corner_radius=4)
            fila.pack(fill="x", pady=1)
            fila.pack_propagate(False)

            datos = [str(r['id_refaccion']), r['nombre'], r['marca'] or '',
                     r['codigo_barras'] or '', f"${r['precio_unitario']:.2f}", str(r['stock'])]

            for dato, w in zip(datos, self.widths):
                ctk.CTkLabel(fila, text=dato, width=w,
                             font=ctk.CTkFont(family="Arial", size=12),
                             anchor="w").pack(side="left", padx=4)

            fila.bind("<Button-1>", lambda e, f=fila, d=r: self.seleccionar(f, d))
            for widget in fila.winfo_children():
                widget.bind("<Button-1>", lambda e, f=fila, d=r: self.seleccionar(f, d))

            self.filas.append((fila, r))

    def seleccionar(self, fila_frame, datos):
        for i, (f, _) in enumerate(self.filas):
            f.configure(fg_color="#EAF2FB" if i % 2 == 0 else "white")
        fila_frame.configure(fg_color="#BDD7EE")
        self.seleccionado = datos

    def abrir_formulario(self, datos=None):
        FormRefaccion(self, datos, self.cargar_refacciones)

    def editar_refaccion(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una refacción primero.")
            return
        self.abrir_formulario(self.seleccionado)

    def eliminar_refaccion(self):
        if not self.seleccionado:
            messagebox.showwarning("Aviso", "Selecciona una refacción primero.")
            return
        nombre = self.seleccionado['nombre']
        if messagebox.askyesno("Confirmar", f"¿Eliminar la refacción '{nombre}'?"):
            try:
                conn = conectar()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM refaccion WHERE id_refaccion=%s",
                               (self.seleccionado['id_refaccion'],))
                conn.commit()
                conn.close()
                self.cargar_refacciones()
            except Exception as e:
                messagebox.showerror("Error", str(e))


class FormRefaccion(ctk.CTkToplevel):
    def __init__(self, master, datos=None, callback=None):
        super().__init__(master)
        self.datos    = datos
        self.callback = callback
        self.title("Nueva Refacción" if not datos else "Editar Refacción")
        self.geometry("460x620")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(self, text="Nueva Refacción" if not datos else "Editar Refacción",
                     font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
                     text_color="#1F3864").pack(pady=(25, 15))

        form = ctk.CTkFrame(self, corner_radius=12)
        form.pack(padx=30, fill="x")

        campos = ["Nombre", "Marca", "Precio Unitario", "Stock"]
        keys   = ["nombre", "marca", "precio_unitario", "stock"]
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

        # ── Campo código de barras con botón de escaneo ──
        ctk.CTkLabel(form, text="Código de Barras",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")

        fila_codigo = ctk.CTkFrame(form, fg_color="transparent")
        fila_codigo.pack(padx=20, fill="x")

        self.entry_codigo = ctk.CTkEntry(fila_codigo, height=38, corner_radius=8,
                                          placeholder_text="Código de barras")
        self.entry_codigo.pack(side="left", fill="x", expand=True)
        if datos and datos.get('codigo_barras'):
            self.entry_codigo.insert(0, datos['codigo_barras'])
        self.entries['codigo_barras'] = self.entry_codigo

        ctk.CTkButton(fila_codigo, text="picale",
                      width=44, height=38, corner_radius=8,
                      fg_color="#2E75B6", hover_color="#1F3864",
                      font=ctk.CTkFont(family="Arial", size=18),
                      command=self.escanear_codigo).pack(side="left", padx=(6, 0))

        # IP del celular
        ctk.CTkLabel(form, text="IP Webcam del celular",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        self.entry_ip = ctk.CTkEntry(form, height=38, corner_radius=8,
                                      placeholder_text="ej: http://192.168.1.100:8080/video")
        self.entry_ip.pack(padx=20, pady=(0, 15), fill="x")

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

    def escanear_codigo(self):
        import threading
        ip = self.entry_ip.get().strip()
        if not ip:
            self.lbl_error.configure(text="Ingresa la IP del celular primero.")
            return
        self.lbl_error.configure(text="Escaneando... apunta al código.", text_color="#2E75B6")
        threading.Thread(target=self._leer_codigo, args=(ip,), daemon=True).start()

    def _leer_codigo(self, ip):
        try:
            import cv2
            from pyzbar import pyzbar

            cap = cv2.VideoCapture(ip)
            if not cap.isOpened():
                self.after(0, lambda: self.lbl_error.configure(
                    text="No se pudo conectar. Verifica la IP.", text_color="#C55A11"))
                return

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                codigos = pyzbar.decode(frame)
                for codigo in codigos:
                    dato = codigo.data.decode('utf-8')
                    cap.release()
                    cv2.destroyAllWindows()
                    # Poner el código en el campo y mostrar éxito
                    self.after(0, lambda d=dato: self._codigo_detectado(d))
                    return

                cv2.imshow('Escaner SIMTAM — Q para cancelar', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            cap.release()
            cv2.destroyAllWindows()
            self.after(0, lambda: self.lbl_error.configure(
                text="Escaneo cancelado.", text_color="#C55A11"))
        except Exception as e:
            self.after(0, lambda: self.lbl_error.configure(
                text=f"Error: {e}", text_color="#C55A11"))

    def _codigo_detectado(self, codigo):
        self.entry_codigo.delete(0, "end")
        self.entry_codigo.insert(0, codigo)
        self.lbl_error.configure(
            text=f"Código detectado: {codigo}", text_color="green")