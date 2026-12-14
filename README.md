## Diagrama Proyecto QR (POO)

```mermaid
classDiagram
    namespace excepciones {
        class Exception {
            <<built-in>>
        }
        class DatoInvalidoError
        class EstudianteNoEncontradoError
        class AsistenciaDuplicadaError
        class SesionCerradaError
    }

    namespace modelos {
        class Persona {
            <<abstract>>
            -__codigo: str
            -__nombre: str
            -__apellido: str
            +codigo() str
            +nombre() str
            +apellido() str
            +nombre_completo() str
            +mostrar_info()* str
            +__str__()* str
        }

        class Estudiante {
            +contador_estudiantes: int$
            -__id_estudiante: int
            -__carrera: str
            +id_estudiante() int
            +carrera() str
            +mostrar_info() str
            +__str__() str
        }

        class Docente {
            -__curso: str
            -__usuario: str
            -__clave: str
            +curso() str
            +usuario() str
            +verificar_credenciales(usuario, clave) bool
            +mostrar_info() str
            +__str__() str
        }

        class SesionClase {
            +contador_sesiones: int$
            -__id_sesion: int
            +curso: str
            +semana: str
            +docente: Docente
            -__fecha: str
            -__token_qr: str
            -__activa: bool
            +id_sesion() int
            +fecha() str
            +token_qr() str
            +activa() bool
            +cerrar_sesion() void
            +__str__() str
        }

        class RegistroAsistencia {
            +estudiante: Estudiante
            +sesion: SesionClase
            -__hora_registro: str
            +estado: str
            +hora_registro() str
            +__str__() str
        }
    }

    namespace database {
        class GestorBaseDatos {
            +nombre_db: str
            #_conectar() Connection
            +crear_tablas() void
            +cargar_datos_iniciales() void
            +registrar_docente(docente) void
            +autenticar_docente(usuario, clave) Docente
            +registrar_estudiante(estudiante) void
            +buscar_estudiante(codigo) Estudiante
            +listar_estudiantes() list
            +crear_sesion(curso, semana, docente) SesionClase
            +obtener_sesion_por_token(token_qr) SesionClase
            +cerrar_sesion_actual(id_sesion) void
            +registrar_asistencia(token_qr, codigo_estudiante) RegistroAsistencia
            +obtener_reporte_sesion(id_sesion) tuple
        }
    }

    namespace servidor_flask {
        class ModuloServidorFlask {
            <<módulo>>
            +HTML_FORMULARIO: str
            +obtener_ip_local() str
            +crear_app_flask(db) Flask
            +iniciar_servidor_flask(db, puerto) void
        }
    }

    namespace app_tkinter {
        class AplicacionAsistencia {
            +root: Tk
            +db: GestorBaseDatos
            +ip_local: str
            +docente_actual: Docente
            +sesion_actual: SesionClase
            +imagen_qr_tk: PhotoImage
            +limpiar_ventana() void
            +mostrar_login() void
            +procesar_login() void
            +mostrar_panel_principal() void
            #_construir_panel_sesion_qr(padre) void
            #_construir_panel_registro_alumno(padre) void
            #_construir_panel_reportes(padre) void
            +iniciar_nueva_sesion() void
            +finalizar_sesion() void
            +guardar_estudiante() void
            +refrescar_datos_tablas() void
            +actualizar_tablas_asistencia() void
            +cerrar_aplicacion_usuario() void
        }
    }

    %% Herencia de excepciones
    Exception <|-- DatoInvalidoError
    Exception <|-- EstudianteNoEncontradoError
    Exception <|-- AsistenciaDuplicadaError
    Exception <|-- SesionCerradaError

    %% Herencia del dominio
    Persona <|-- Estudiante
    Persona <|-- Docente

    %% Asociaciones del dominio
    SesionClase --> "1" Docente : asignada a
    RegistroAsistencia --> "1" Estudiante : pertenece a
    RegistroAsistencia --> "1" SesionClase : registrado en

    %% Composición y relaciones de la interfaz
    AplicacionAsistencia *-- "1" GestorBaseDatos : posee
    AplicacionAsistencia --> "0..1" Docente : docente_actual
    AplicacionAsistencia --> "0..1" SesionClase : sesion_actual
    AplicacionAsistencia ..> ModuloServidorFlask : inicia hilo
    AplicacionAsistencia ..> Estudiante : instancia

    %% Dependencias de servidor y persistencia
    ModuloServidorFlask ..> GestorBaseDatos : consulta
    GestorBaseDatos ..> Docente : persiste
    GestorBaseDatos ..> Estudiante : persiste
    GestorBaseDatos ..> SesionClase : persiste
    GestorBaseDatos ..> RegistroAsistencia : persiste

