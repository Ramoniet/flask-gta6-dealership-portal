import os
from pathlib import Path

from flask import current_app
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import delete, inspect, select, update
from sqlalchemy.dialects.sqlite import insert

from .catalogo_gta import CAPTURAS_DESCARGADAS, FICHAS_GTA, WEB_GTA_TOWN, imagen_catalogo
from .utils import COLORES, generar_imagen


db = SQLAlchemy()

CATEGORIAS = ("Super", "Deportivos", "Clásicos", "Muscle", "Cupés", "SUV", "Todoterrenos")
ORDENES = {"recientes": "Más recientes", "precio_asc": "Menor precio", "precio_desc": "Mayor precio"}
ESTADISTICAS = {"velocidad": "Velocidad", "aceleracion": "Aceleración", "frenada": "Frenada", "manejo": "Manejo"}
PRECIO_MAXIMO = 999_999_999


class Vehiculo(db.Model):
    __table_args__ = {"sqlite_autoincrement": True}

    id = db.Column(db.Integer, primary_key=True)
    marca = db.Column(db.String(60), nullable=False)
    nombre = db.Column(db.String(80), nullable=False)
    precio = db.Column(db.Integer, nullable=False)
    categoria = db.Column(db.String(16), nullable=False)
    plazas = db.Column(db.Integer, nullable=False)
    etiqueta = db.Column(db.String(32), nullable=False, default="")
    imagen = db.Column(db.String(512), nullable=False)
    velocidad = db.Column(db.Integer, nullable=False)
    aceleracion = db.Column(db.Integer, nullable=False)
    frenada = db.Column(db.Integer, nullable=False)
    manejo = db.Column(db.Integer, nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    ficha_gta_id = db.Column(db.String(48))
    archivado = db.Column(db.Boolean, nullable=False, server_default="0")

    @property
    def modelo(self):
        return f"{self.marca} {self.nombre}"

    @property
    def ficha_gta(self):
        return FICHAS_GTA.get(self.ficha_gta_id)

    @property
    def fuente_captura(self):
        if self.ficha_gta_id in CAPTURAS_DESCARGADAS:
            return self.ficha_gta.fuente_imagen
        return None

    def como_dict(self):
        datos = {
            campo.name: getattr(self, campo.name)
            for campo in self.__table__.columns
            if campo.name not in {"ficha_gta_id", "archivado"}
        }
        datos["imagen"] = imagen_catalogo(self.imagen)
        ficha = self.ficha_gta
        if ficha:
            datos["plazas"] = ficha.plazas
            datos["frenada"] = None
            datos["precio_demo"] = True
            datos["gta_vi"] = {
                "escala": 10,
                "estadisticas": ficha.puntuaciones,
                "traccion": ficha.traccion,
                "fuente_datos": WEB_GTA_TOWN + self.ficha_gta_id,
                "fuente_imagen": self.fuente_captura,
            }
        return datos


class Cartera(db.Model):
    propietario = db.Column(db.String(48), primary_key=True)
    saldo = db.Column(db.Integer, nullable=False)


class Compra(db.Model):
    __table_args__ = {"sqlite_autoincrement": True}

    id = db.Column(db.Integer, primary_key=True)
    propietario = db.Column(db.ForeignKey("cartera.propietario"), nullable=False, index=True)
    vehiculo_id = db.Column(db.Integer, nullable=False)
    modelo = db.Column(db.String(141), nullable=False)
    precio = db.Column(db.Integer, nullable=False)
    imagen = db.Column(db.String(512), nullable=False)
    color = db.Column(db.String(16), nullable=False)

    def para_garaje(self):
        return {
            "id": self.id,
            "vehiculo_id": self.vehiculo_id,
            "modelo": self.modelo,
            "precio": self.precio,
            "imagen": self.imagen,
            "color": COLORES[self.color],
            "reventa": self.precio * 75 // 100,
        }


CATALOGO_ANTERIOR = (
    ("Sable", "V12 Strada"), ("Arden", "Faro GT"), ("Vértice", "Siroco RS"),
    ("Costera", "Brisa Targa"), ("Meridiano", "Ícaro R"), ("Roca", "Bastión 440"),
    ("Sable", "Alción Competizione"), ("Nadir", "Delta XR"),
)


def seed_database():
    carpeta = Path(current_app.config["UPLOAD_FOLDER"]) if os.getenv("VERCEL") else Path(current_app.static_folder) / "img"
    current_app.config["IMAGEN_GENERICA"] = generar_imagen(carpeta, "catalogo-generico", 4)
    with db.engine.begin() as conexion:
        # Serializa la inicialización si se ejecutan dos procesos a la vez.
        conexion.exec_driver_sql("BEGIN IMMEDIATE")
        db.metadata.create_all(conexion)
        if conexion.exec_driver_sql("PRAGMA user_version").scalar_one() >= 1:
            return
        columnas = {columna["name"] for columna in inspect(conexion).get_columns("vehiculo")}
        if "ficha_gta_id" not in columnas:
            conexion.exec_driver_sql("ALTER TABLE vehiculo ADD COLUMN ficha_gta_id VARCHAR(48)")
        if "archivado" not in columnas:
            conexion.exec_driver_sql("ALTER TABLE vehiculo ADD COLUMN archivado BOOLEAN NOT NULL DEFAULT 0")

        for indice, (marca, nombre) in enumerate(CATALOGO_ANTERIOR, start=1):
            conexion.execute(
                update(Vehiculo).where(
                    Vehiculo.marca == marca, Vehiculo.nombre == nombre,
                    Vehiculo.imagen.in_(f"catalogo-{indice}{ext}" for ext in (".svg", ".jpg", ".jpeg", ".png")),
                ).values(archivado=True)
            )

        filas = []
        for clave, ficha in FICHAS_GTA.items():
            filas.append({
                "marca": ficha.marca, "nombre": ficha.nombre, "precio": ficha.precio_demo,
                "categoria": ficha.categoria, "plazas": ficha.plazas or 0, "etiqueta": ficha.etiqueta,
                "imagen": ficha.imagen, "descripcion": ficha.descripcion, "ficha_gta_id": clave,
                "velocidad": round(ficha.velocidad * 10), "aceleracion": round(ficha.aceleracion * 10),
                "manejo": round(ficha.manejo * 10), "frenada": 0,
            })
        conexion.execute(insert(Vehiculo), filas)
        conexion.exec_driver_sql("PRAGMA user_version = 1")


def _entero(valor, etiqueta, minimo, maximo):
    if isinstance(valor, str) and valor.isascii() and valor.isdecimal() and len(valor) <= 10:
        valor = int(valor)
    if type(valor) is not int or not minimo <= valor <= maximo:
        raise ValueError(f"{etiqueta} debe ser un entero entre {minimo} y {maximo}.")
    return valor


def validar_vehiculo(datos):
    campos = {}
    for campo, limite in (("marca", 60), ("nombre", 80), ("descripcion", 1200), ("etiqueta", 32)):
        texto = datos.get(campo, "")
        if not isinstance(texto, str) or len(texto.strip()) > limite:
            raise ValueError(f"{campo.capitalize()} debe ser texto de hasta {limite} caracteres.")
        if campo != "etiqueta" and not texto.strip():
            raise ValueError(f"{campo.capitalize()} es obligatorio.")
        campos[campo] = texto.strip()
    categoria = datos.get("categoria")
    if categoria not in CATEGORIAS:
        raise ValueError("Selecciona una categoría válida.")
    campos["categoria"] = categoria
    campos["precio"] = _entero(datos.get("precio"), "Precio", 1, PRECIO_MAXIMO)
    campos["plazas"] = _entero(datos.get("plazas"), "Plazas", 1, 8)
    for campo, etiqueta in ESTADISTICAS.items():
        campos[campo] = _entero(datos.get(campo), etiqueta, 0, 100)
    return campos


def consultar_catalogo(filtros):
    categoria = filtros.get("categoria", "")
    orden = filtros.get("orden") or "recientes"
    precio_max = filtros.get("precio_max", "")
    consulta = select(Vehiculo).where(Vehiculo.archivado.is_(False))
    if categoria:
        if categoria not in CATEGORIAS:
            raise ValueError("Selecciona una categoría válida.")
        consulta = consulta.where(Vehiculo.categoria == categoria)
    if precio_max:
        limite = _entero(precio_max, "Precio máximo", 0, PRECIO_MAXIMO)
        consulta = consulta.where(Vehiculo.precio <= limite)
    if orden not in ORDENES:
        raise ValueError("Selecciona un orden válido.")
    if orden == "precio_asc":
        consulta = consulta.order_by(Vehiculo.precio.asc())
    elif orden == "precio_desc":
        consulta = consulta.order_by(Vehiculo.precio.desc())
    return db.session.scalars(consulta.order_by(Vehiculo.id.desc())).all()


def vehiculo_o_404(id):
    return db.first_or_404(
        select(Vehiculo).where(Vehiculo.id == id, Vehiculo.archivado.is_(False)),
        description="Vehículo no encontrado.",
    )


def estado_garaje(propietario):
    cartera = db.session.get(Cartera, propietario)
    if cartera is None:
        return current_app.config["SALDO_INICIAL"], []
    compras = db.session.scalars(
        select(Compra).where(Compra.propietario == propietario).order_by(Compra.id.desc())
    )
    return cartera.saldo, [compra.para_garaje() for compra in compras]


def _asegurar_cartera(propietario):
    alta = insert(Cartera).values(propietario=propietario, saldo=current_app.config["SALDO_INICIAL"])
    db.session.execute(alta.on_conflict_do_nothing(index_elements=[Cartera.propietario]))


def comprar(propietario, coche, color):
    _asegurar_cartera(propietario)
    cargo = db.session.execute(
        update(Cartera).where(Cartera.propietario == propietario, Cartera.saldo >= coche.precio)
        .values(saldo=Cartera.saldo - coche.precio)
    )
    if not cargo.rowcount:
        db.session.rollback()
        return False
    db.session.add(Compra(
        propietario=propietario, vehiculo_id=coche.id, modelo=coche.modelo,
        precio=coche.precio, imagen=coche.imagen, color=color,
    ))
    db.session.commit()
    return True


def vender(propietario, compra_id):
    compra = db.session.execute(
        delete(Compra).where(Compra.id == compra_id, Compra.propietario == propietario)
        .returning(Compra.modelo, Compra.precio)
    ).one_or_none()
    if compra is None:
        db.session.rollback()
        return None
    importe = compra.precio * 75 // 100
    db.session.execute(
        update(Cartera).where(Cartera.propietario == propietario).values(saldo=Cartera.saldo + importe)
    )
    db.session.commit()
    return compra.modelo, importe


def restablecer_saldo(propietario):
    alta = insert(Cartera).values(propietario=propietario, saldo=current_app.config["SALDO_INICIAL"])
    db.session.execute(alta.on_conflict_do_update(
        index_elements=[Cartera.propietario], set_={"saldo": alta.excluded.saldo}
    ))
    db.session.commit()
