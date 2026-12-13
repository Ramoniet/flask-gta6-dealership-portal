"""Rutas, segmentos dinámicos y parámetros de consulta."""

from flask import Flask, abort, request, url_for

app = Flask(__name__)
VEHICULOS = {"strada": "Sable V12 Strada", "faro": "Arden Faro GT"}


@app.route("/")
def inicio():
    enlace = url_for("ficha", slug="strada", vista="breve")
    return f'<h1>Ejemplo de rutas</h1><a href="{enlace}">Abrir ficha breve</a>'


@app.route("/vehiculos/<slug>")
def ficha(slug):
    nombre = VEHICULOS.get(slug)
    if nombre is None:
        abort(404)
    if request.args.get("vista") == "breve":
        return nombre
    return f"<h1>{nombre}</h1><p>Vehículo disponible en el catálogo.</p>"


if __name__ == "__main__":
    app.run(debug=True)
