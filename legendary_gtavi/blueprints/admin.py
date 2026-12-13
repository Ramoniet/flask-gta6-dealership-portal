from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename

from ..models import CATEGORIAS, ESTADISTICAS, Vehiculo, consultar_catalogo, db, validar_vehiculo, vehiculo_o_404
from ..utils import admin_required, clave_admin_valida


bp = Blueprint("admin", __name__, url_prefix="/admin")
FIRMAS = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff"}


def _ruta_subida(archivo):
    nombre = Path(secure_filename(archivo.filename))
    extension = nombre.suffix.lower()
    firma = FIRMAS.get(extension)
    if firma is None or archivo.stream.read(len(firma)) != firma:
        raise ValueError("Sube una imagen JPG o PNG válida.")
    archivo.stream.seek(0)
    return Path(current_app.config["UPLOAD_FOLDER"]) / f"{uuid4().hex}-{nombre.stem[:70]}{extension}"


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        if clave_admin_valida(request.form.get("clave", "")):
            session["admin"] = True
            session.pop("csrf_token", None)
            flash("Sesión de administración iniciada.", "exito")
            return redirect(url_for("admin.index"), code=303)
        flash("La clave de administración es incorrecta.", "aviso")
    return render_template("admin.html", login=True)


@bp.post("/logout")
@admin_required
def logout():
    session.pop("admin", None)
    session.pop("csrf_token", None)
    flash("Sesión de administración cerrada.", "exito")
    return redirect(url_for("shop.index"), code=303)


def _panel(datos=None, estado=200):
    return render_template(
        "admin.html", coches=consultar_catalogo({}), datos=datos or {},
        categorias=CATEGORIAS, estadisticas=ESTADISTICAS,
    ), estado


@bp.get("")
@admin_required
def index():
    return _panel()


@bp.post("")
@admin_required
def alta():
    archivo = request.files.get("imagen")
    try:
        datos = validar_vehiculo(request.form)
        destino = _ruta_subida(archivo) if archivo else None
    except ValueError as error:
        flash(str(error), "aviso")
        return _panel(request.form, 400)
    imagen = f"subidas/{destino.name}" if destino else current_app.config["IMAGEN_GENERICA"]
    coche = Vehiculo(**datos, imagen=imagen)
    try:
        if destino:
            archivo.save(destino)
        db.session.add(coche)
        db.session.commit()
    except Exception:
        db.session.rollback()
        if destino:
            destino.unlink(missing_ok=True)
        raise
    flash(f"{coche.modelo} añadido al catálogo.", "exito")
    return redirect(url_for("admin.index"), code=303)


@bp.post("/borrar/<int:id>")
@admin_required
def baja(id):
    coche = vehiculo_o_404(id)
    modelo = coche.modelo
    db.session.delete(coche)
    db.session.commit()
    flash(f"{modelo} retirado del catálogo.", "exito")
    return redirect(url_for("admin.index"), code=303)
