"""GET presenta un formulario y POST redirige al resultado."""

from flask import Flask, redirect, request, url_for
from markupsafe import escape

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def formulario():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        if not nombre:
            return "Escribe un nombre para continuar.", 400
        return redirect(url_for("saludo", nombre=nombre), code=303)
    return """<h1>Reserva una prueba</h1><form method="post">
        <label>Nombre <input name="nombre" required></label>
        <button>Enviar</button></form>"""


@app.get("/saludo")
def saludo():
    return f"<p>Hola, {escape(request.args.get('nombre', 'visitante'))}.</p>"


if __name__ == "__main__":
    app.run(debug=True)
