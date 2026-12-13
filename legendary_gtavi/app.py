import os
import sys
from hmac import compare_digest
from pathlib import Path
from secrets import token_hex, token_urlsafe

from flask import Flask, abort, g, jsonify, render_template, request, send_from_directory, session
from werkzeug.exceptions import HTTPException

# Admite tanto «python app.py» como «python -m legendary_gtavi.app».
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from legendary_gtavi.blueprints import admin, api, garage, shop
from legendary_gtavi.catalogo_gta import FOTOS_LOCALES, imagen_catalogo
from legendary_gtavi.config import Config
from legendary_gtavi.models import db, estado_garaje, seed_database
from legendary_gtavi.utils import currency


def create_app(test_config=None):
    if os.getenv("VERCEL"):
        instancia = Path("/tmp/instance")
    else:
        instancia = Path(__file__).resolve().parents[1] / "instance"

    app = Flask(__name__, instance_path=str(instancia))
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    instancia.mkdir(parents=True, exist_ok=True)

    if not app.config["SECRET_KEY"]:
        archivo_clave = instancia / "session.key"
        try:
            with archivo_clave.open("x", encoding="ascii") as archivo:
                archivo.write(token_hex(32))
        except FileExistsError:
            pass
        app.config["SECRET_KEY"] = archivo_clave.read_text(encoding="ascii")

    carpeta_fotos_catalogo = Path(app.static_folder) / "img" / "subidas"
    subidas = Path(app.config["UPLOAD_FOLDER"] or carpeta_fotos_catalogo)
    subidas.mkdir(parents=True, exist_ok=True)
    app.config["UPLOAD_FOLDER"] = subidas

    db.init_app(app)
    for blueprint in (shop.bp, garage.bp, admin.bp, api.bp):
        app.register_blueprint(blueprint)
    app.add_template_filter(currency)
    app.add_template_filter(imagen_catalogo)

    @app.get("/static/img/subidas/<path:archivo>")
    def imagen_subida(archivo):
        carpeta = carpeta_fotos_catalogo if archivo in FOTOS_LOCALES.values() else subidas
        respuesta = send_from_directory(carpeta, archivo)
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        return respuesta

    @app.before_request
    def comprobar_formulario():
        if request.method == "POST" and not request.path.startswith("/api/"):
            esperado = session.get("csrf_token")
            recibido = request.form.get("csrf_token", "")
            if not esperado or not compare_digest(esperado.encode(), recibido.encode()):
                abort(400, description="El formulario ha caducado. Vuelve a abrir la página.")

    @app.context_processor
    def datos_visitante():
        if g.get("error_interno"):
            return {"saldo": None, "total_garaje": 0}
        if "propietario" not in session:
            session["propietario"] = token_hex(24)
        if "csrf_token" not in session:
            session["csrf_token"] = token_urlsafe(24)
        modificada = session.modified
        session["saldo"], session["garaje"] = estado_garaje(session["propietario"])
        session.modified = modificada
        return {
            "saldo": session["saldo"],
            "garaje": session["garaje"],
            "total_garaje": len(session["garaje"]),
            "csrf_token": session["csrf_token"],
        }

    @app.after_request
    def guardar_sesion(respuesta):
        # La sesión expone el garaje a las vistas. SQLite conserva su estado
        # para que el tamaño de la cookie no crezca con cada compra.
        if "garaje" in session:
            modificada = session.modified
            session.pop("garaje")
            session.pop("saldo")
            session.modified = modificada
        return respuesta

    def responder_error(error):
        if request.path.startswith("/api/"):
            respuesta = error.get_response()
            respuesta.set_data(app.json.dumps({"error": error.description, "codigo": error.code}))
            respuesta.content_type = "application/json"
            if error.code == 401:
                respuesta.headers["WWW-Authenticate"] = "Bearer"
            return respuesta
        return render_template("error.html", codigo=error.code, mensaje=error.description), error.code

    @app.errorhandler(404)
    @app.errorhandler(HTTPException)
    def error_http(error):
        return responder_error(error)

    @app.errorhandler(500)
    def error_interno(error):
        g.error_interno = True
        db.session.rollback()
        return responder_error(error)

    with app.app_context():
        seed_database()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)