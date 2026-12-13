"""Selección documentada de coches de GTA VI para el catálogo inicial."""

from dataclasses import dataclass


GALERIA_ROCKSTAR = "https://www.rockstargames.com/VI/media/screenshots"
WEB_GTA_TOWN = "https://gtatown.com/garage/vehicles/"
CDN_ROCKSTAR = "https://www.rockstargames.com/VI/_next/static/media/"
METRICAS_GTA = {
    "velocidad": "Velocidad",
    "aceleracion": "Aceleración",
    "manejo": "Manejo en asfalto",
    "todoterreno": "Aptitud todoterreno",
    "resistencia": "Resistencia",
}


@dataclass(frozen=True)
class FichaGTA:
    marca: str
    nombre: str
    categoria: str
    plazas: int | None
    traccion: str | None
    precio_demo: int
    etiqueta: str
    descripcion: str
    imagen: str
    fuente_imagen: str
    velocidad: float
    aceleracion: float
    manejo: float
    todoterreno: float
    resistencia: float

    @property
    def modelo(self):
        return f"{self.marca} {self.nombre}"

    @property
    def puntuaciones(self):
        return {campo: getattr(self, campo) for campo in METRICAS_GTA}


DESTACADO = "grotti-cheetah-95"

# Datos de juego de GTA Town. Cada clave es el identificador de su ficha pública.
FICHAS_GTA = {
    DESTACADO: FichaGTA(
        "Grotti", "Cheetah ’95", "Super", 2, "Trasera", 2_890_000, "Ultimate Edition",
        "Superdeportivo de 1995 con decoración retro blanca y roja en la Ultimate Edition.",
        CDN_ROCKSTAR + "ULTIMATE_EDITION_GROTTI_CHEETAH_01.0a.wy3s_ogjey.jpg?akim=1&imdensity=1&imwidth=3840",
        GALERIA_ROCKSTAR, 6.6, 5.9, 6.5, 4.4, 3.0,
    ),
    "venturas-blvd-elegy": FichaGTA(
        "Annis", "Venturas BLVD Elegy ’90", "Cupés", 2, "Integral", 1_840_000, "GTA+",
        "Variante de carrocería ensanchada del Elegy de 1990, disponible con GTA+ desde el capítulo 3.",
        "https://api.leonidahub.org/media/gallery/annis-venturas-blvd-elegy-del-90-d866bae9eccd-3840x2160.jpg",
        "https://www.rockstargames.com/VI/gta-plus", 7.6, 8.6, 6.8, 4.0, 3.7,
    ),
    "bravado-banshee": FichaGTA(
        "Bravado", "Banshee", "Deportivos", 2, "Trasera", 1_320_000, "Deportivo",
        "Descapotable de dos plazas con propulsión trasera. Figura en la lista de Randy.",
        "https://gtatown.com/img/pc/vehicles/bravado-banshee-294.webp",
        WEB_GTA_TOWN + "bravado-banshee", 6.0, 6.3, 5.8, 3.8, 3.0,
    ),
    "vapid-dominator-buggy-67": FichaGTA(
        "Vapid", "Dominator Buggy ’67", "Todoterrenos", 2, None, 1_090_000, "Paradise Garage",
        "Preparación todoterreno del Dominator de 1967. La Ultimate Edition incluye el vehículo con el garaje de Paradise.",
        CDN_ROCKSTAR + "ULTIMATE_EDITION_VAPID_BUGGY_01.0jxfiql~371ik.jpg?akim=1&imdensity=1&imwidth=3840",
        GALERIA_ROCKSTAR, 5.0, 6.1, 3.5, 6.7, 3.0,
    ),
    "vapid-stanier-55": FichaGTA(
        "Vapid", "Stanier ’55", "Muscle", 2, "Trasera", 920_000, "Vintage Vice City",
        "Sedán clásico de 1955. El pack Vintage Vice City lo incluye junto al garaje de Shore Court.",
        CDN_ROCKSTAR + "VINTAGE_VICE_CITY_PACK_VAPID_STANIER_01.004m_8d1~qngy.jpg?akim=1&imdensity=1&imwidth=3840",
        GALERIA_ROCKSTAR, 3.9, 3.7, 3.2, 3.7, 3.0,
    ),
    "pegassi-toros": FichaGTA(
        "Pegassi", "Toros", "SUV", 4, "Integral", 2_350_000, "SUV",
        "SUV de cuatro plazas y tracción integral. Figura en la lista de Randy.",
        "https://gtatown.com/img/pc/vehicles/pegassi-toros-294.webp",
        WEB_GTA_TOWN + "pegassi-toros", 6.0, 7.0, 4.6, 5.1, 3.0,
    ),
    "buckingham-windsor-drop": FichaGTA(
        "Buckingham", "Windsor Drop", "Cupés", None, None, 2_160_000, "Descapotable",
        "Descapotable de lujo que puede encontrarse en Status Auto Imports, en Vice City.",
        "https://gtatown.com/img/pc/vehicles/buckingham-windsor-drop-294.webp",
        WEB_GTA_TOWN + "buckingham-windsor-drop", 6.0, 6.9, 4.7, 4.3, 3.0,
    ),
    "vapid-ganado-70": FichaGTA(
        "Vapid", "Ganado ’70", "Muscle", None, None, 680_000, "Pickup",
        "Pickup que conduce Jason en el primer capítulo. La Ultimate Edition incluye una preparación Retro Build.",
        "https://gtatown.com/img/pc/vehicles/vapid-ganado-70-294.webp",
        WEB_GTA_TOWN + "vapid-ganado-70", 4.7, 5.3, 3.6, 4.5, 3.0,
    ),
}

CAPTURAS_DESCARGADAS = {
    DESTACADO: "grotti-cheetah-95.jpg",
    "venturas-blvd-elegy": "venturas-blvd-elegy.jpg",
    "vapid-dominator-buggy-67": "vapid-dominator-buggy-67.jpg",
    "vapid-stanier-55": "vapid-stanier-55.jpg",
}

FOTOS_LOCALES = {
    **CAPTURAS_DESCARGADAS,
    "bravado-banshee": "gta-6-bravado-banshee-location-where-find.png",
    "pegassi-toros": "Pegassi_Toros_.png",
    "buckingham-windsor-drop": "buckingham-windsor-drop-cinematic.png",
    "vapid-ganado-70": "Vapid-Ganado-Retro-Build.png",
}

# Resuelve las referencias originales también para los coches que ya están en el garaje.
REEMPLAZOS_DE_IMAGEN = {
    FICHAS_GTA[clave].imagen: f"subidas/{archivo}"
    for clave, archivo in FOTOS_LOCALES.items()
}


def imagen_catalogo(imagen):
    return REEMPLAZOS_DE_IMAGEN.get(imagen, imagen)
