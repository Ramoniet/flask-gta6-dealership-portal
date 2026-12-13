from flask import Blueprint, abort, current_app, jsonify, render_template, request, url_for
from sqlalchemy import delete

from ..models import Vehiculo, consultar_catalogo, db, validar_vehiculo, vehiculo_o_404
from ..utils import admin_required


bp = Blueprint("api", __name__, url_prefix="/api/v1")
EJEMPLO = {
    "marca": "Marisma", "nombre": "Salina GT", "precio": 975000, "categoria": "Deportivos",
    "plazas": 2, "etiqueta": "Nuevo", "velocidad": 84, "aceleracion": 81,
    "frenada": 76, "manejo": 88, "descripcion": "Cupé de dos plazas con motor delantero.",
}


@bp.get("/vehiculos")
def listado():
    try:
        coches = consultar_catalogo(request.args)
    except ValueError as error:
        abort(400, description=str(error))
    return jsonify([coche.como_dict() for coche in coches])


@bp.get("/vehiculos/<int:id>")
def detalle(id):
    coche = vehiculo_o_404(id)
    return jsonify(coche.como_dict())


@bp.post("/vehiculos")
@admin_required
def crear():
    datos = request.get_json()
    if not isinstance(datos, dict):
        abort(400, description="El cuerpo debe ser un objeto JSON.")
    try:
        campos = validar_vehiculo(datos)
    except ValueError as error:
        abort(400, description=str(error))
    coche = Vehiculo(**campos, imagen=current_app.config["IMAGEN_GENERICA"])
    db.session.add(coche)
    db.session.commit()
    return jsonify(coche.como_dict()), 201, {"Location": url_for("api.detalle", id=coche.id)}


@bp.delete("/vehiculos/<int:id>")
@admin_required
def borrar(id):
    borrado = db.session.execute(delete(Vehiculo).where(Vehiculo.id == id, Vehiculo.archivado.is_(False)))
    if not borrado.rowcount:
        abort(404, description="Vehículo no encontrado.")
    db.session.commit()
    return jsonify({"mensaje": "Vehículo eliminado.", "id": id})


@bp.get("/docs")
def docs():
    return render_template("api_docs.html", ejemplo=EJEMPLO)
