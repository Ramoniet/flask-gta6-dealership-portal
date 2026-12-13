"""Renderización de una plantilla con bucles y condiciones."""

from flask import Flask, render_template, request
from jinja2 import DictLoader

app = Flask(__name__)
app.jinja_loader = DictLoader({"catalogo.html": """
<!doctype html>
<html lang="es"><meta charset="utf-8"><title>Catálogo</title>
<h1>Catálogo</h1>
{% if coches %}
  <ul>{% for coche in coches %}<li>{{ coche }}</li>{% endfor %}</ul>
{% else %}
  <p>No hay vehículos disponibles.</p>
{% endif %}
</html>
"""})


@app.get("/")
def catalogo():
    coches = [] if request.args.get("vacio") == "1" else ["Sable V12 Strada", "Arden Faro GT"]
    return render_template("catalogo.html", coches=coches)


if __name__ == "__main__":
    app.run(debug=True)
