## Diagrama de Clases (POO)

```mermaid
classDiagram
    class Persona {
        <<abstract>>
        -codigo: str
        -nombre: str
        -apellido: str
        +nombre_completo() str
        +mostrar_info()* str
    }

    class Estudiante {
        +contador_estudiantes: int
        -id_estudiante: int
        -carrera: str
        +mostrar_info() str
    }

    class Docente {
        -curso: str
        -usuario: str
        -__clave: str
        +verificar_credenciales(usuario, clave) bool
        +mostrar_info() str
    }

    class SesionClase {
        +contador_sesiones: int
        -id_sesion: int
        +curso: str
        +semana: str
        -fecha: str
        -token_qr: str
        -activa: bool
        +cerrar_sesion() void
    }

    class RegistroAsistencia {
        +estudiante: Estudiante
        +sesion: SesionClase
        -hora_registro: str
        +estado: str
    }

    class GestorBaseDatos {
        +nombre_db: str
        +autenticar_docente(usuario, clave) Docente
        +registrar_estudiante(est) void
        +crear_sesion(curso, semana, doc) SesionClase
        +registrar_asistencia(token, cod) RegistroAsistencia
        +obtener_reporte_sesion(id_sesion) tuple
    }

    class AplicacionAsistencia {
        +db: GestorBaseDatos
        +ip_local: str
        +docente_actual: Docente
        +sesion_actual: SesionClase
        +iniciar_nueva_sesion() void
        +finalizar_sesion() void
    }

    Persona <|-- Estudiante : Herencia
    Persona <|-- Docente : Herencia
    Docente "1" -- "0..*" SesionClase : Crea
    Estudiante "1" -- "0..*" RegistroAsistencia : Registra
    SesionClase "1" -- "0..*" RegistroAsistencia : Contiene
    AplicacionAsistencia --> GestorBaseDatos : Usa
    GestorBaseDatos ..> RegistroAsistencia : Persiste
