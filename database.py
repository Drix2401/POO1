import sqlite3
from excepciones import (
    DatoInvalidoError,
    EstudianteNoEncontradoError,
    AsistenciaDuplicadaError,
    SesionCerradaError
)
from modelos import Estudiante, Docente, SesionClase, RegistroAsistencia


class GestorBaseDatos:
    def __init__(self, nombre_db="asistencia.db"):
        self.nombre_db = nombre_db
        self.crear_tablas()
        self.cargar_datos_iniciales()

    def _conectar(self):
        conn = sqlite3.connect(self.nombre_db)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def crear_tablas(self):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS docentes (
                    codigo TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    curso TEXT NOT NULL,
                    usuario TEXT UNIQUE NOT NULL,
                    clave TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS estudiantes (
                    codigo TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    carrera TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sesiones (
                    id_sesion INTEGER PRIMARY KEY AUTOINCREMENT,
                    curso TEXT NOT NULL,
                    semana TEXT NOT NULL,
                    docente_codigo TEXT NOT NULL,
                    fecha TEXT NOT NULL,
                    token_qr TEXT UNIQUE NOT NULL,
                    activa INTEGER NOT NULL,
                    FOREIGN KEY (docente_codigo) REFERENCES docentes(codigo)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS asistencias (
                    id_asistencia INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_sesion INTEGER NOT NULL,
                    estudiante_codigo TEXT NOT NULL,
                    hora_registro TEXT NOT NULL,
                    estado TEXT NOT NULL,
                    UNIQUE(id_sesion, estudiante_codigo),
                    FOREIGN KEY (id_sesion) REFERENCES sesiones(id_sesion),
                    FOREIGN KEY (estudiante_codigo) REFERENCES estudiantes(codigo)
                )
            """)

    def cargar_datos_iniciales(self):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM docentes")
            if cursor.fetchone()[0] == 0:
                docente_demo = Docente("DOC01", "Ruben", "Reinoso", "Programación Orientada a Objetos", "admin", "1234")
                self.registrar_docente(docente_demo)

            cursor.execute("SELECT COUNT(*) FROM estudiantes")
            if cursor.fetchone()[0] == 0:
                alumnos_demo = [
                    Estudiante("2024001", "Marco", "De La Cruz", "Ingeniería de Sistemas"),
                    Estudiante("2024002", "Joseph", "Cueto", "Ingeniería de Sistemas"),
                    Estudiante("2024003", "Grecia", "Olaya", "Ingeniería de Sistemas"),
                    Estudiante("2024004", "Luis", "Ramirez", "Ingeniería de Sistemas")
                ]
                for alumno in alumnos_demo:
                    self.registrar_estudiante(alumno)

    def registrar_docente(self, docente):
        if not isinstance(docente, Docente):
            raise DatoInvalidoError("Se requiere un objeto Docente.")
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR IGNORE INTO docentes (codigo, nombre, apellido, curso, usuario, clave) VALUES (?, ?, ?, ?, ?, ?)",
                (docente.codigo, docente.nombre, docente.apellido, docente.curso, docente.usuario, "1234")
            )

    def autenticar_docente(self, usuario, clave):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT codigo, nombre, apellido, curso, usuario, clave FROM docentes WHERE usuario = ?",
                (str(usuario).strip(),)
            )
            fila = cursor.fetchone()
            if fila:
                docente = Docente(fila[0], fila[1], fila[2], fila[3], fila[4], fila[5])
                if docente.verificar_credenciales(usuario, clave):
                    return docente
        return None

    def registrar_estudiante(self, estudiante):
        if not isinstance(estudiante, Estudiante):
            raise DatoInvalidoError("Se requiere un objeto Estudiante.")
        with self._conectar() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO estudiantes (codigo, nombre, apellido, carrera) VALUES (?, ?, ?, ?)",
                    (estudiante.codigo, estudiante.nombre, estudiante.apellido, estudiante.carrera)
                )
            except sqlite3.IntegrityError:
                raise DatoInvalidoError(f"Ya existe un estudiante registrado con el código {estudiante.codigo}.")

    def buscar_estudiante(self, codigo):
        cod = str(codigo).strip().upper()
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT codigo, nombre, apellido, carrera FROM estudiantes WHERE codigo = ?",
                (cod,)
            )
            fila = cursor.fetchone()
            if not fila:
                raise EstudianteNoEncontradoError(f"El código {cod} no está registrado en el sistema.")
            return Estudiante(fila[0], fila[1], fila[2], fila[3])

    def listar_estudiantes(self):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT codigo, nombre, apellido, carrera FROM estudiantes ORDER BY apellido, nombre")
            filas = cursor.fetchall()
            return [Estudiante(f[0], f[1], f[2], f[3]) for f in filas]

    def crear_sesion(self, curso, semana, docente):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE sesiones SET activa = 0 WHERE activa = 1")
            sesion = SesionClase(curso, semana, docente)
            cursor.execute(
                "INSERT INTO sesiones (curso, semana, docente_codigo, fecha, token_qr, activa) VALUES (?, ?, ?, ?, ?, ?)",
                (sesion.curso, sesion.semana, docente.codigo, sesion.fecha, sesion.token_qr, 1)
            )
            id_generado = cursor.lastrowid
            return SesionClase(sesion.curso, sesion.semana, docente, sesion.fecha, sesion.token_qr, True, id_generado)

    def obtener_sesion_por_token(self, token_qr):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT s.id_sesion, s.curso, s.semana, s.fecha, s.token_qr, s.activa,
                       d.codigo, d.nombre, d.apellido, d.curso, d.usuario, d.clave
                FROM sesiones s
                JOIN docentes d ON s.docente_codigo = d.codigo
                WHERE s.token_qr = ?
            """, (str(token_qr).strip().upper(),))
            fila = cursor.fetchone()
            if not fila:
                raise DatoInvalidoError("Código QR de sesión inválido o inexistente.")
            docente = Docente(fila[6], fila[7], fila[8], fila[9], fila[10], fila[11])
            return SesionClase(fila[1], fila[2], docente, fila[3], fila[4], bool(fila[5]), fila[0])

    def cerrar_sesion_actual(self, id_sesion):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE sesiones SET activa = 0 WHERE id_sesion = ?", (id_sesion,))

    def registrar_asistencia(self, token_qr, codigo_estudiante):
        sesion = self.obtener_sesion_por_token(token_qr)
        if not sesion.activa:
            raise SesionCerradaError("Esta sesión ya fue cerrada por el docente.")

        estudiante = self.buscar_estudiante(codigo_estudiante)
        registro = RegistroAsistencia(estudiante, sesion)

        with self._conectar() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO asistencias (id_sesion, estudiante_codigo, hora_registro, estado) VALUES (?, ?, ?, ?)",
                    (sesion.id_sesion, estudiante.codigo, registro.hora_registro, registro.estado)
                )
            except sqlite3.IntegrityError:
                raise AsistenciaDuplicadaError(f"El estudiante {estudiante.nombre_completo} ya registró su asistencia en esta sesión.")

        return registro

    def obtener_reporte_sesion(self, id_sesion):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT e.codigo, e.nombre, e.apellido, e.carrera, a.hora_registro, a.estado
                FROM asistencias a
                JOIN estudiantes e ON a.estudiante_codigo = e.codigo
                WHERE a.id_sesion = ?
                ORDER BY a.hora_registro ASC
            """, (id_sesion,))
            presentes = cursor.fetchall()

            codigos_presentes = {fila[0] for fila in presentes}
            todos = self.listar_estudiantes()
            ausentes = [est for est in todos if est.codigo not in codigos_presentes]

            return presentes, ausentes