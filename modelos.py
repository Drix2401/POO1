from abc import ABC, abstractmethod
from datetime import datetime
import uuid
from excepciones import DatoInvalidoError, SesionCerradaError


class Persona(ABC):
    def __init__(self, codigo, nombre, apellido):
        self.codigo = codigo
        self.nombre = nombre
        self.apellido = apellido

    @property
    def codigo(self):
        return self.__codigo

    @codigo.setter
    def codigo(self, valor):
        if not valor or not str(valor).strip():
            raise DatoInvalidoError("El código no puede estar vacío.")
        self.__codigo = str(valor).strip().upper()

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not str(valor).strip():
            raise DatoInvalidoError("El nombre no puede estar vacío.")
        self.__nombre = str(valor).strip().title()

    @property
    def apellido(self):
        return self.__apellido

    @apellido.setter
    def apellido(self, valor):
        if not valor or not str(valor).strip():
            raise DatoInvalidoError("El apellido no puede estar vacío.")
        self.__apellido = str(valor).strip().title()

    @property
    def nombre_completo(self):
        return f"{self.apellido}, {self.nombre}"

    @abstractmethod
    def mostrar_info(self):
        pass

    @abstractmethod
    def __str__(self):
        pass


class Estudiante(Persona):
    contador_estudiantes = 0

    def __init__(self, codigo, nombre, apellido, carrera):
        super().__init__(codigo, nombre, apellido)
        Estudiante.contador_estudiantes += 1
        self.__id_estudiante = Estudiante.contador_estudiantes
        self.carrera = carrera

    @property
    def id_estudiante(self):
        return self.__id_estudiante

    @property
    def carrera(self):
        return self.__carrera

    @carrera.setter
    def carrera(self, valor):
        if not valor or not str(valor).strip():
            raise DatoInvalidoError("La carrera no puede estar vacía.")
        self.__carrera = str(valor).strip()

    def mostrar_info(self):
        return f"Estudiante [{self.codigo}] - {self.nombre_completo} ({self.carrera})"

    def __str__(self):
        return self.mostrar_info()


class Docente(Persona):
    def __init__(self, codigo, nombre, apellido, curso, usuario, clave):
        super().__init__(codigo, nombre, apellido)
        self.curso = curso
        self.usuario = usuario
        self.__clave = str(clave)

    @property
    def curso(self):
        return self.__curso

    @curso.setter
    def curso(self, valor):
        if not valor or not str(valor).strip():
            raise DatoInvalidoError("El curso no puede estar vacío.")
        self.__curso = str(valor).strip()

    @property
    def usuario(self):
        return self.__usuario

    @usuario.setter
    def usuario(self, valor):
        if not valor or not str(valor).strip():
            raise DatoInvalidoError("El usuario no puede estar vacío.")
        self.__usuario = str(valor).strip()

    def verificar_credenciales(self, usuario, clave):
        return self.usuario == str(usuario).strip() and self.__clave == str(clave)

    def mostrar_info(self):
        return f"Docente [{self.codigo}] - {self.nombre_completo} | Curso: {self.curso}"

    def __str__(self):
        return self.mostrar_info()


class SesionClase:
    contador_sesiones = 0

    def __init__(self, curso, semana, docente, fecha=None, token_qr=None, activa=True, id_sesion=None):
        if not isinstance(docente, Docente):
            raise DatoInvalidoError("La sesión debe estar asignada a un objeto Docente válido.")
        if not semana or not str(semana).strip():
            raise DatoInvalidoError("Debe seleccionar una semana válida.")

        if id_sesion is None:
            SesionClase.contador_sesiones += 1
            self.__id_sesion = SesionClase.contador_sesiones
        else:
            self.__id_sesion = id_sesion

        self.curso = curso
        self.semana = str(semana).strip().upper()
        self.docente = docente
        self.__fecha = fecha if fecha else datetime.now().strftime("%Y-%m-%d")
        self.__token_qr = token_qr if token_qr else uuid.uuid4().hex[:8].upper()
        self.__activa = bool(activa)

    @property
    def id_sesion(self):
        return self.__id_sesion

    @property
    def fecha(self):
        return self.__fecha

    @property
    def token_qr(self):
        return self.__token_qr

    @property
    def activa(self):
        return self.__activa

    def cerrar_sesion(self):
        self.__activa = False

    def __str__(self):
        estado = "Activa" if self.__activa else "Cerrada"
        return f"Sesión #{self.id_sesion} ({self.fecha}) - {self.curso}: {self.semana} [{estado}]"


class RegistroAsistencia:
    def __init__(self, estudiante, sesion, hora_registro=None, estado="Presente"):
        if not isinstance(estudiante, Estudiante):
            raise DatoInvalidoError("Se requiere un objeto Estudiante válido.")
        if not isinstance(sesion, SesionClase):
            raise DatoInvalidoError("Se requiere un objeto SesionClase válido.")
        if not sesion.activa:
            raise SesionCerradaError("La sesión ya está cerrada. No se pueden registrar más asistencias.")

        self.estudiante = estudiante
        self.sesion = sesion
        self.__hora_registro = hora_registro if hora_registro else datetime.now().strftime("%H:%M:%S")
        self.estado = estado

    @property
    def hora_registro(self):
        return self.__hora_registro

    def __str__(self):
        return f"{self.estudiante.codigo} | {self.estudiante.nombre_completo} | {self.hora_registro} | {self.estado}"