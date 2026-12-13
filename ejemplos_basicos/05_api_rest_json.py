"""Una API JSON con datos en memoria y códigos de estado HTTP."""

from flask import Flask, jsonify, request, url_for

app = Flask(__name__)
coches = {1: "Sable V12 Strada"}


@app.get("/vehiculos")
def listar():
    return jsonify([{"id": id, "nombre": nombre} for id, nombre in coches.items()])


@app.get("/vehiculos/<int:id>")
def detalle(id):
    if id not in coches:
        return jsonify(error="Vehículo no encontrado"), 404
    return jsonify(id=id, nombre=coches[id])


@app.post("/vehiculos")
def crear():
    datos = request.get_json(silent=True)
    nombre = datos.get("nombre") if isinstance(datos, dict) else None
    if not isinstance(nombre, str) or not nombre.strip():
        return jsonify(error="El nombre es obligatorio"), 400
    id = max(coches) + 1
    coches[id] = nombre.strip()
    return jsonify(id=id, nombre=coches[id]), 201, {"Location": url_for("detalle", id=id)}


if __name__ == "__main__":
    app.run(debug=True)
