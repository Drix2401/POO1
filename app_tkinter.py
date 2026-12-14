from tkinter import *
from tkinter import ttk, messagebox
import qrcode
from PIL import Image, ImageTk

from excepciones import DatoInvalidoError
from modelos import Estudiante
from database import GestorBaseDatos
from servidor_flask import iniciar_servidor_flask, obtener_ip_local


class AplicacionAsistencia:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Control de Asistencia por QR")
        self.root.geometry("1020x640+120+40")
        self.root.configure(bg="#f1f5f9")

        self.db = GestorBaseDatos()
        iniciar_servidor_flask(self.db, puerto=5000)

        self.ip_local = obtener_ip_local()
        self.docente_actual = None
        self.sesion_actual = None
        self.imagen_qr_tk = None

        self.mostrar_login()

    def limpiar_ventana(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def mostrar_login(self):
        self.limpiar_ventana()

        marco_login = Frame(self.root, bg="white", padx=40, pady=35, relief=RIDGE, bd=1)
        marco_login.place(relx=0.5, rely=0.5, anchor=CENTER)

        Label(
            marco_login,
            text="Control de Asistencia QR",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#1e293b"
        ).grid(row=0, column=0, columnspan=2, pady=(0, 5))

        Label(
            marco_login,
            text="Acceso exclusivo para docentes",
            font=("Arial", 10),
            bg="white",
            fg="#64748b"
        ).grid(row=1, column=0, columnspan=2, pady=(0, 20))

        Label(marco_login, text="Usuario:", font=("Arial", 11), bg="white").grid(row=2, column=0, sticky=W, pady=6)
        self.entry_usuario = Entry(marco_login, font=("Arial", 11), width=24)
        self.entry_usuario.insert(0, "admin")
        self.entry_usuario.grid(row=2, column=1, pady=6, padx=(10, 0))

        Label(marco_login, text="Contraseña:", font=("Arial", 11), bg="white").grid(row=3, column=0, sticky=W, pady=6)
        self.entry_clave = Entry(marco_login, font=("Arial", 11), width=24, show="*")
        self.entry_clave.insert(0, "1234")
        self.entry_clave.grid(row=3, column=1, pady=6, padx=(10, 0))

        Button(
            marco_login,
            text="Ingresar al Sistema",
            font=("Arial", 11, "bold"),
            bg="#2563eb",
            fg="white",
            padx=15,
            pady=6,
            cursor="hand2",
            command=self.procesar_login
        ).grid(row=4, column=0, columnspan=2, pady=(20, 0))

    def procesar_login(self):
        usuario = self.entry_usuario.get()
        clave = self.entry_clave.get()

        docente = self.db.autenticar_docente(usuario, clave)
        if docente:
            self.docente_actual = docente
            self.mostrar_panel_principal()
        else:
            messagebox.showerror("Error de acceso", "Usuario o contraseña incorrectos.")

    def mostrar_panel_principal(self):
        self.limpiar_ventana()

        barra_superior = Frame(self.root, bg="#1e293b", padx=20, pady=12)
        barra_superior.pack(fill=X)

        Label(
            barra_superior,
            text=f"{self.docente_actual.mostrar_info()}",
            font=("Arial", 11, "bold"),
            bg="#1e293b",
            fg="white"
        ).pack(side=LEFT)

        Button(
            barra_superior,
            text="Cerrar Sesión",
            font=("Arial", 9, "bold"),
            bg="#dc2626",
            fg="white",
            padx=10,
            command=self.cerrar_aplicacion_usuario
        ).pack(side=RIGHT)

        contenedor = Frame(self.root, bg="#f1f5f9", padx=15, pady=15)
        contenedor.pack(fill=BOTH, expand=True)

        panel_izquierdo = Frame(contenedor, bg="#f1f5f9", width=360)
        panel_izquierdo.pack(side=LEFT, fill=Y, padx=(0, 15))

        panel_derecho = Frame(contenedor, bg="#f1f5f9")
        panel_derecho.pack(side=RIGHT, fill=BOTH, expand=True)

        self._construir_panel_sesion_qr(panel_izquierdo)
        self._construir_panel_registro_alumno(panel_izquierdo)
        self._construir_panel_reportes(panel_derecho)

        self.actualizar_tablas_asistencia()

    def _construir_panel_sesion_qr(self, padre):
        marco = LabelFrame(
            padre,
            text=" 1. Sesión de Clase y Código QR ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=15,
            pady=12
        )
        marco.pack(fill=X, pady=(0, 12))

        Label(marco, text="Semana:", bg="white", font=("Arial", 10)).grid(row=0, column=0, sticky=W)
        semanas = [f"SEMANA {i}" for i in range(1, 17)]
        self.combo_semana = ttk.Combobox(marco, values=semanas, font=("Arial", 10), width=23, state="readonly")
        self.combo_semana.current(0)
        self.combo_semana.grid(row=0, column=1, padx=(8, 0), pady=4)

        frame_botones = Frame(marco, bg="white")
        frame_botones.grid(row=1, column=0, columnspan=2, pady=8)

        Button(
            frame_botones,
            text="Generar QR de Clase",
            bg="#16a34a",
            fg="white",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=4,
            command=self.iniciar_nueva_sesion
        ).pack(side=LEFT, padx=4)

        Button(
            frame_botones,
            text="Finalizar Toma",
            bg="#ea580c",
            fg="white",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=4,
            command=self.finalizar_sesion
        ).pack(side=LEFT, padx=4)

        self.label_qr = Label(
            marco,
            text="Seleccione la semana y genere\nel código QR de asistencia",
            bg="#f8fafc",
            fg="#64748b",
            width=32,
            height=11,
            relief=SOLID,
            bd=1
        )
        self.label_qr.grid(row=2, column=0, columnspan=2, pady=6)

        self.label_url_qr = Label(
            marco,
            text="URL: Sin sesión activa",
            bg="white",
            fg="#2563eb",
            font=("Arial", 8, "bold"),
            wraplength=310
        )
        self.label_url_qr.grid(row=3, column=0, columnspan=2)

    def _construir_panel_registro_alumno(self, padre):
        marco = LabelFrame(
            padre,
            text=" 2. Registrar Nuevo Estudiante ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=15,
            pady=10
        )
        marco.pack(fill=X)

        campos = ["Código:", "Nombres:", "Apellidos:", "Carrera:"]
        self.entries_alumno = {}

        for idx, texto in enumerate(campos):
            Label(marco, text=texto, bg="white", font=("Arial", 9)).grid(row=idx, column=0, sticky=W, pady=3)
            ent = Entry(marco, font=("Arial", 9), width=26)
            ent.grid(row=idx, column=1, padx=(8, 0), pady=3)
            self.entries_alumno[texto] = ent

        Button(
            marco,
            text="Guardar Estudiante",
            bg="#2563eb",
            fg="white",
            font=("Arial", 9, "bold"),
            padx=12,
            pady=4,
            command=self.guardar_estudiante
        ).grid(row=4, column=0, columnspan=2, pady=(8, 2))

    def _construir_panel_reportes(self, padre):
        marco_presentes = LabelFrame(
            padre,
            text=" Estudiantes Presentes (Escaneo en vivo) ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=10,
            pady=8
        )
        marco_presentes.pack(fill=BOTH, expand=True, pady=(0, 10))

        self.label_contador = Label(
            marco_presentes,
            text="Presentes: 0 | Ausentes: 0",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#0f172a"
        )
        self.label_contador.pack(anchor=W, pady=(0, 5))

        cols_p = ("codigo", "nombre", "carrera", "hora", "estado")
        self.tabla_presentes = ttk.Treeview(marco_presentes, columns=cols_p, show="headings", height=8)
        self.tabla_presentes.heading("codigo", text="Código")
        self.tabla_presentes.heading("nombre", text="Apellidos y Nombres")
        self.tabla_presentes.heading("carrera", text="Carrera")
        self.tabla_presentes.heading("hora", text="Hora")
        self.tabla_presentes.heading("estado", text="Estado")

        self.tabla_presentes.column("codigo", width=85, anchor=CENTER)
        self.tabla_presentes.column("nombre", width=190)
        self.tabla_presentes.column("carrera", width=165)
        self.tabla_presentes.column("hora", width=80, anchor=CENTER)
        self.tabla_presentes.column("estado", width=80, anchor=CENTER)
        self.tabla_presentes.pack(fill=BOTH, expand=True)

        marco_ausentes = LabelFrame(
            padre,
            text=" Estudiantes Ausentes ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=10,
            pady=8
        )
        marco_ausentes.pack(fill=BOTH, expand=True)

        cols_a = ("codigo", "nombre", "carrera")
        self.tabla_ausentes = ttk.Treeview(marco_ausentes, columns=cols_a, show="headings", height=7)
        self.tabla_ausentes.heading("codigo", text="Código")
        self.tabla_ausentes.heading("nombre", text="Apellidos y Nombres")
        self.tabla_ausentes.heading("carrera", text="Carrera")

        self.tabla_ausentes.column("codigo", width=100, anchor=CENTER)
        self.tabla_ausentes.column("nombre", width=250)
        self.tabla_ausentes.column("carrera", width=230)
        self.tabla_ausentes.pack(fill=BOTH, expand=True)

    def iniciar_nueva_sesion(self):
        semana = self.combo_semana.get()
        try:
            self.sesion_actual = self.db.crear_sesion(self.docente_actual.curso, semana, self.docente_actual)
            url_asistencia = f"http://{self.ip_local}:5000/asistencia/{self.sesion_actual.token_qr}"

            qr = qrcode.QRCode(box_size=6, border=2)
            qr.add_data(url_asistencia)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white").resize((190, 190))

            self.imagen_qr_tk = ImageTk.PhotoImage(img)
            self.label_qr.config(image=self.imagen_qr_tk, text="", width=190, height=190)
            self.label_url_qr.config(text=f"URL: {url_asistencia}")

            self.refrescar_datos_tablas()
            messagebox.showinfo("Sesión Iniciada", f"{semana} iniciada correctamente.\nToken: {self.sesion_actual.token_qr}")
        except DatoInvalidoError as e:
            messagebox.showwarning("Dato inválido", str(e))

    def finalizar_sesion(self):
        if not self.sesion_actual or not self.sesion_actual.activa:
            messagebox.showinfo("Aviso", "No hay ninguna sesión activa en este momento.")
            return

        self.db.cerrar_sesion_actual(self.sesion_actual.id_sesion)
        self.sesion_actual.cerrar_sesion()
        self.label_url_qr.config(text="SESIÓN CERRADA - Registro finalizado")
        messagebox.showinfo("Sesión Cerrada", f"Se cerró la toma de asistencia para {self.sesion_actual.semana}.")

    def guardar_estudiante(self):
        codigo = self.entries_alumno["Código:"].get()
        nombre = self.entries_alumno["Nombres:"].get()
        apellido = self.entries_alumno["Apellidos:"].get()
        carrera = self.entries_alumno["Carrera:"].get()

        try:
            nuevo_est = Estudiante(codigo, nombre, apellido, carrera)
            self.db.registrar_estudiante(nuevo_est)
            for ent in self.entries_alumno.values():
                ent.delete(0, END)
            self.refrescar_datos_tablas()
            messagebox.showinfo("Registro exitoso", f"Estudiante {nuevo_est.nombre_completo} registrado.")
        except DatoInvalidoError as e:
            messagebox.showerror("Error de validación", str(e))

    def refrescar_datos_tablas(self):
        for item in self.tabla_presentes.get_children():
            self.tabla_presentes.delete(item)
        for item in self.tabla_ausentes.get_children():
            self.tabla_ausentes.delete(item)

        if self.sesion_actual:
            presentes, ausentes = self.db.obtener_reporte_sesion(self.sesion_actual.id_sesion)
            for p in presentes:
                self.tabla_presentes.insert("", END, values=(p[0], f"{p[2]}, {p[1]}", p[3], p[4], p[5]))
            for a in ausentes:
                self.tabla_ausentes.insert("", END, values=(a.codigo, a.nombre_completo, a.carrera))
            self.label_contador.config(text=f"{self.sesion_actual.semana} | Presentes: {len(presentes)} | Ausentes: {len(ausentes)}")
        else:
            todos = self.db.listar_estudiantes()
            for a in todos:
                self.tabla_ausentes.insert("", END, values=(a.codigo, a.nombre_completo, a.carrera))
            self.label_contador.config(text=f"Presentes: 0 | Registrados en padrón: {len(todos)}")

    def actualizar_tablas_asistencia(self):
        if self.docente_actual:
            self.refrescar_datos_tablas()
            self.root.after(3000, self.actualizar_tablas_asistencia)

    def cerrar_aplicacion_usuario(self):
        self.docente_actual = None
        self.sesion_actual = None
        self.mostrar_login()


if __name__ == "__main__":
    ventana = Tk()
    app = AplicacionAsistencia(ventana)
    ventana.mainloop()