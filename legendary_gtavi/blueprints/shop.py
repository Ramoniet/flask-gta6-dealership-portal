from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..catalogo_gta import DESTACADO, FICHAS_GTA, METRICAS_GTA, WEB_GTA_TOWN
from ..models import CATEGORIAS, ESTADISTICAS, ORDENES, comprar, consultar_catalogo, vehiculo_o_404
from ..utils import COLORES


bp = Blueprint("shop", __name__)


@bp.get("/")
def index():
    try:
        coches = consultar_catalogo(request.args)
    except ValueError as error:
        flash(str(error), "aviso")
        coches = consultar_catalogo({})
    return render_template(
        "index.html", coches=coches, categorias=CATEGORIAS, ordenes=ORDENES,
        filtros=request.args, destacado=FICHAS_GTA[DESTACADO],
    )


@bp.get("/vehiculo/<int:id>")
def detalle(id):
    coche = vehiculo_o_404(id)
    ficha = coche.ficha_gta
    estadisticas = ficha.puntuaciones if ficha else {campo: getattr(coche, campo) for campo in ESTADISTICAS}
    return render_template(
        "detalle.html", coche=coche, ficha=ficha, colores=COLORES, estadisticas=estadisticas,
        etiquetas=METRICAS_GTA if ficha else ESTADISTICAS, escala=10 if ficha else 100,
        fuente_datos=WEB_GTA_TOWN + coche.ficha_gta_id if ficha else None,
    )


@bp.post("/vehiculo/<int:id>")
def compra(id):
    coche = vehiculo_o_404(id)
    color = request.form.get("color")
    if color not in COLORES:
        flash("Selecciona un color de pintura válido.", "aviso")
    elif comprar(session["propietario"], coche, color):
        flash(f"{coche.modelo} entregado en tu garaje.", "exito")
        return redirect(url_for("garage.index"), code=303)
    else:
        flash("Saldo insuficiente para realizar la compra.", "aviso")
    return redirect(url_for("shop.detalle", id=id), code=303)
