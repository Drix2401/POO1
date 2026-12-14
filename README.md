## Diagrama Proyecto QR (POO)

```mermaid
classDiagram
    direction LR

    class Persona {
        <<abstract>>
        -__codigo: str
        -__nombre: str
        -__apellido: str
        +nombre_completo() str
        +mostrar_info()* str
    }

    class Estudiante {
        +contador_estudiantes: int$
        -__id_estudiante: int
        -__carrera: str
        +mostrar_info() str
    }

    class Docente {
        -__curso: str
        -__usuario: str
        -__clave: str
        +verificar_credenciales(usuario, clave) bool
        +mostrar_info() str
    }

    class SesionClase {
        +contador_sesiones: int$
        -__id_sesion: int
        +curso: str
        +semana: str
        -__fecha: str
        -__token_qr: str
        -__activa: bool
        +cerrar_sesion() void
    }

    class RegistroAsistencia {
        -__hora_registro: str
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
        +ip_local: str
        +iniciar_nueva_sesion() void
        +finalizar_sesion() void
        +guardar_estudiante() void
        +actualizar_tablas_asistencia() void
    }

    Persona <|-- Estudiante
    Persona <|-- Docente
    SesionClase --> "1" Docente : asignada a
    RegistroAsistencia --> "1" Estudiante : de alumno
    RegistroAsistencia --> "1" SesionClase : en sesión
    AplicacionAsistencia *-- "1" GestorBaseDatos : posee
    AplicacionAsistencia --> "0..1" Docente : docente_actual
    AplicacionAsistencia --> "0..1" SesionClase : sesion_actual
    GestorBaseDatos ..> RegistroAsistencia : persiste
```
