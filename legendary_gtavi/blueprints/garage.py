from flask import Blueprint, flash, redirect, render_template, session, url_for

from ..models import restablecer_saldo, vender
from ..utils import currency


bp = Blueprint("garage", __name__, url_prefix="/garaje")


@bp.get("")
def index():
    return render_template("garaje.html")


@bp.post("/vender/<int:compra_id>")
def venta(compra_id):
    venta_realizada = vender(session["propietario"], compra_id)
    if venta_realizada:
        modelo, importe = venta_realizada
        flash(f"{modelo} vendido. Se han abonado {currency(importe)} en tu cartera.", "exito")
    else:
        flash("El vehículo ya no está en tu garaje.", "aviso")
    return redirect(url_for("garage.index"), code=303)


@bp.post("/recargar")
def recarga():
    restablecer_saldo(session["propietario"])
    flash("Se ha restablecido el saldo de la demostración.", "exito")
    return redirect(url_for("garage.index"), code=303)
