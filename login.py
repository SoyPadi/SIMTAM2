import customtkinter as ctk
import mysql.connector
import hashlib

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'A7Padilla52',
    'database': 'simtam_db'
}

class LoginForm(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SIMTAM — Acceso al Sistema")
        self.state("zoomed")
        self.resizable(True, True)

        # ── Contenido centrado ──
        centro = ctk.CTkFrame(self, fg_color="transparent")
        centro.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(centro, text="SIMTAM",
                     font=ctk.CTkFont(family="Arial", size=48, weight="bold"),
                     text_color="#1F3864").pack(pady=(0, 8))

        ctk.CTkLabel(centro, text="Sistema de Gestión de Taller Automotriz",
                     font=ctk.CTkFont(family="Arial", size=14),
                     text_color="#2E75B6").pack(pady=(0, 30))

        self.frame = ctk.CTkFrame(centro, corner_radius=12, width=400)
        self.frame.pack(fill="x")

        ctk.CTkLabel(self.frame, text="Usuario",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=30, pady=(25, 4), fill="x")
        self.entry_user = ctk.CTkEntry(
            self.frame, placeholder_text="Ingrese su usuario",
            height=42, corner_radius=8, width=340
        )
        self.entry_user.pack(padx=30, fill="x")

        ctk.CTkLabel(self.frame, text="Contraseña",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     anchor="w").pack(padx=30, pady=(15, 4), fill="x")
        self.entry_pass = ctk.CTkEntry(
            self.frame, placeholder_text="Ingrese su contraseña",
            show="*", height=42, corner_radius=8, width=340
        )
        self.entry_pass.pack(padx=30, pady=(0, 25), fill="x")

        self.lbl_error = ctk.CTkLabel(
            centro, text="", text_color="#C55A11",
            font=ctk.CTkFont(family="Arial", size=12)
        )
        self.lbl_error.pack(pady=(10, 0))

        self.btn_login = ctk.CTkButton(
            centro, text="Iniciar Sesión",
            height=48, corner_radius=8, width=400,
            fg_color="#1F3864", hover_color="#2E75B6",
            font=ctk.CTkFont(family="Arial", size=15, weight="bold"),
            command=self.login
        )
        self.btn_login.pack(pady=(8, 0))

    def login(self):
        username = self.entry_user.get().strip()
        password  = self.entry_pass.get()
        p_hash    = hashlib.sha256(password.encode()).hexdigest()

        if not username or not password:
            self.lbl_error.configure(text="Complete todos los campos.")
            return
        try:
            conn   = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM usuario WHERE username=%s "
                "AND password_hash=%s AND activo=1",
                (username, p_hash)
            )
            user = cursor.fetchone()
            conn.close()
            if user:
                self.withdraw()
                from menu import MenuPrincipal
                menu = MenuPrincipal(user)
                menu.protocol("WM_DELETE_WINDOW", self.quit)
                menu.mainloop()
            else:
                self.lbl_error.configure(text_color="#C55A11", text="Usuario o contraseña incorrectos.")
        except Exception as e:
            self.lbl_error.configure(text=f"Error de conexión: {e}")

if __name__ == "__main__":
    app = LoginForm()
    app.mainloop()