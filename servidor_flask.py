import socket
import threading
from flask import Flask, request, render_template_string
from excepciones import (
    DatoInvalidoError,
    EstudianteNoEncontradoError,
    AsistenciaDuplicadaError,
    SesionCerradaError
)

HTML_FORMULARIO = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Registro de Asistencia</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f0f2f5;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            padding: 16px;
        }
        .card {
            background: white;
            padding: 28px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
            width: 100%;
            max-width: 380px;
            text-align: center;
        }
        h2 {
            color: #1a202c;
            margin-bottom: 6px;
        }
        .curso {
            color: #4a5568;
            font-size: 14px;
            margin-bottom: 20px;
        }
        input[type="text"] {
            width: 100%;
            padding: 12px;
            margin-bottom: 16px;
            border: 1px solid #cbd5e0;
            border-radius: 8px;
            font-size: 16px;
            box-sizing: border-box;
            text-align: center;
            text-transform: uppercase;
        }
        button {
            width: 100%;
            padding: 12px;
            background-color: #2563eb;
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
        }
        button:hover {
            background-color: #1d4ed8;
        }
        .alerta {
            margin-top: 18px;
            padding: 12px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
        }
        .exito {
            background-color: #dcfce7;
            color: #166534;
            border: 1px solid #86efac;
        }
        .error {
            background-color: #fee2e2;
            color: #991b1b;
            border: 1px solid #fca5a5;
        }
    </style>
</head>
<body>
    <div class="card">
        <h2>Control de Asistencia</h2>
        <div class="curso">
            <strong>{{ curso }}</strong><br>
            {{ semana }} ({{ fecha }})
        </div>

        {% if activa %}
        <form method="POST">
            <input type="text" name="codigo" placeholder="Ingresa tu código (Ej: 2024001)" required autofocus>
            <button type="submit">Registrar Asistencia</button>
        </form>
        {% endif %}

        {% if mensaje %}
        <div class="alerta {{ tipo }}">
            {{ mensaje }}
        </div>
        {% endif %}
    </div>
</body>
</html>
"""


def obtener_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def crear_app_flask(db):
    app = Flask(__name__)

    @app.route("/asistencia/<token_qr>", methods=["GET", "POST"])
    def marcar_asistencia(token_qr):
        try:
            sesion = db.obtener_sesion_por_token(token_qr)
        except DatoInvalidoError as e:
            return render_template_string(
                HTML_FORMULARIO,
                curso="Sesión no encontrada",
                semana="",
                fecha="",
                activa=False,
                mensaje=str(e),
                tipo="error"
            )

        if not sesion.activa:
            return render_template_string(
                HTML_FORMULARIO,
                curso=sesion.curso,
                semana=sesion.semana,
                fecha=sesion.fecha,
                activa=False,
                mensaje="Esta sesión ya fue cerrada por el docente.",
                tipo="error"
            )

        mensaje = None
        tipo = None

        if request.method == "POST":
            codigo = request.form.get("codigo", "")
            try:
                registro = db.registrar_asistencia(token_qr, codigo)
                mensaje = f"Asistencia registrada: {registro.estudiante.nombre_completo} ({registro.hora_registro})"
                tipo = "exito"
            except (
                DatoInvalidoError,
                EstudianteNoEncontradoError,
                AsistenciaDuplicadaError,
                SesionCerradaError
            ) as e:
                mensaje = str(e)
                tipo = "error"

        return render_template_string(
            HTML_FORMULARIO,
            curso=sesion.curso,
            semana=sesion.semana,
            fecha=sesion.fecha,
            activa=True,
            mensaje=mensaje,
            tipo=tipo
        )

    return app


def iniciar_servidor_flask(db, puerto=5000):
    app = crear_app_flask(db)
    hilo = threading.Thread(
        target=lambda: app.run(host="0.0.0.0", port=puerto, debug=False, use_reloader=False),
        daemon=True
    )
    hilo.start()