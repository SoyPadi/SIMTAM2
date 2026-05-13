import customtkinter as ctk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class MenuPrincipal(ctk.CTkToplevel):
    def __init__(self, usuario):
        super().__init__()

        self.usuario = usuario
        self.title("SIMTAM")
        self.state("zoomed")
        self.resizable(True, True)

        # ── HEADER ──
        header = ctk.CTkFrame(self, fg_color="#1F3864", corner_radius=0, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="SIMTAM",
                     font=ctk.CTkFont(family="Arial", size=26, weight="bold"),
                     text_color="white").pack(side="left", padx=25)

        ctk.CTkLabel(header, text=f"👤 {usuario['username']}   |   Rol: {usuario['rol']}",
                     font=ctk.CTkFont(family="Arial", size=12),
                     text_color="#A8C4E0").pack(side="right", padx=25)

        # ── BODY: sidebar + contenido ──
        body = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        body.pack(fill="both", expand=True)

        # ── SIDEBAR ──
        sidebar = ctk.CTkFrame(body, fg_color="#2C3E50", corner_radius=0, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="Módulos",
                     font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
                     text_color="#A8C4E0").pack(pady=(20, 10))

        modulos = [
            ("Clientes",            self.abrir_clientes),
            ("Vehículos",           self.abrir_vehiculos),
            ("Mecánicos",           self.abrir_mecanicos),
            ("Órdenes de Trabajo",  self.abrir_ordenes),
            ("Refacciones",         self.abrir_refacciones),
            ("Servicios",           self.abrir_servicios),
            ("Facturación",         self.abrir_facturacion),
        ]

        for texto, comando in modulos:
            ctk.CTkButton(
                sidebar, text=texto,
                height=45, corner_radius=0, anchor="w",
                fg_color="transparent", hover_color="#1F3864",
                font=ctk.CTkFont(family="Arial", size=13),
                text_color="white",
                command=comando
            ).pack(fill="x", padx=5, pady=2)

        # Cerrar sesión abajo
        ctk.CTkButton(
            sidebar, text="Cerrar Sesión",
            height=45, corner_radius=0, anchor="w",
            fg_color="transparent", hover_color="#6B0000",
            font=ctk.CTkFont(family="Arial", size=13),
            text_color="#FF9999",
            command=self.cerrar_sesion
        ).pack(fill="x", padx=5, pady=2, side="bottom")

        # ── ÁREA DE CONTENIDO ──
        self.contenido = ctk.CTkFrame(body, fg_color="#F0F4F8", corner_radius=0)
        self.contenido.pack(side="left", fill="both", expand=True)

        self.mostrar_inicio()

    def limpiar_contenido(self):
        for widget in self.contenido.winfo_children():
            widget.destroy()

    def mostrar_inicio(self):
        self.limpiar_contenido()
        centro = ctk.CTkFrame(self.contenido, fg_color="transparent")
        centro.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(centro, text="Bienvenido a SIMTAM",
                     font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
                     text_color="#1F3864").pack(pady=(0, 10))

        ctk.CTkLabel(centro, text="Selecciona un módulo del panel izquierdo",
                     font=ctk.CTkFont(family="Arial", size=14),
                     text_color="gray").pack()

    def abrir_clientes(self):
        self.limpiar_contenido()
        from clientes import ClientesPanel
        ClientesPanel(self.contenido)

    def abrir_vehiculos(self):
        self.limpiar_contenido()
        from vehiculos import VehiculosPanel
        VehiculosPanel(self.contenido)

    def abrir_mecanicos(self):
        self.limpiar_contenido()
        from mecanicos import MecanicosPanel
        MecanicosPanel(self.contenido)

    def abrir_ordenes(self):
        self.limpiar_contenido()
        from ordenes import OrdenesPanel
        OrdenesPanel(self.contenido)

    def abrir_refacciones(self):
        self.limpiar_contenido()
        from refacciones import RefaccionesPanel
        RefaccionesPanel(self.contenido)

    def abrir_servicios(self):
        self.limpiar_contenido()
        from servicios import ServiciosPanel
        ServiciosPanel(self.contenido)

    def abrir_facturacion(self):
        self.limpiar_contenido()
        from facturacion import FacturacionPanel
        FacturacionPanel(self.contenido)

    def cerrar_sesion(self):
        self.destroy()
        self.quit()


if __name__ == "__main__":
    app = ctk.CTk()
    app.withdraw()
    usuario_prueba = {"username": "admin", "rol": "admin"}
    menu = MenuPrincipal(usuario_prueba)
    menu.mainloop()