"""Sesión firmada y control de acceso mediante un decorador."""

from functools import wraps
from secrets import token_hex
from flask import Flask, abort, redirect, request, session, url_for

app = Flask(__name__)
app.secret_key = token_hex(32)


def vip_required(vista):
    @wraps(vista)
    def comprobar(*args, **kwargs):
        if not session.get("vip"):
            abort(403)
        return vista(*args, **kwargs)
    return comprobar


@app.route("/", methods=["GET", "POST"])
def pase():
    if request.method == "POST":
        session["vip"] = True
        return redirect(url_for("sala"), code=303)
    return '<form method="post"><button>Activar pase VIP de demo</button></form>'


@app.get("/sala")
@vip_required
def sala():
    return "<h1>Sala VIP</h1><p>Pase activo en esta sesión.</p>"


if __name__ == "__main__":
    app.run(debug=True)
