from functools import wraps
from hmac import compare_digest
from pathlib import Path
from tempfile import NamedTemporaryFile

from flask import abort, current_app, flash, redirect, request, session, url_for


COLORES = {
    "carmesi": ("Rojo Carmesí", "#de283e"),
    "rosa": ("Rosa Neón Vice", "#ff52ae"),
    "blanco": ("Blanco Alpino", "#edeaff"),
    "negro": ("Negro Carbón", "#25252d"),
    "azul": ("Azul Eléctrico", "#429bff"),
}

# Distintos perfiles de techo y carrocería para las ilustraciones del catálogo.
PERFILES = (
    ("M158 158 235 111Q288 94 353 111L445 153 494 161 563 183Q584 194 584 219L571 234 64 234 51 214 61 189 102 172Z",
     "M188 155 246 119Q282 108 309 113L312 153Z",
     "M323 114Q344 115 358 124L418 150 328 153Z"),
    ("M133 158 209 104Q246 89 318 96L409 143 531 160 572 184 577 222 555 235 62 235 49 213 57 178Z",
     "M158 151 217 111Q240 102 266 103L266 148Z",
     "M278 103 316 105 384 141 279 147Z"),
    ("M131 157 199 125 255 124 276 109 327 110 385 151 509 155 574 180 590 204 576 232 58 232 44 210 57 177Z",
     "M268 149 282 117 325 118 360 147Z",
     ""),
    ("M121 152 188 112Q212 96 298 97L385 135 522 146 580 168 598 198 586 235 55 235 40 213 44 178Z",
     "M153 146 196 119Q221 106 256 106L254 144Z",
     "M268 105 302 107 365 138 268 144Z"),
)
PALETAS = (
    ("#f03953", "#620d24", 0), ("#e0ad7b", "#714434", 1),
    ("#a587ff", "#453078", 2), ("#9ce0d4", "#245756", 2),
    ("#e5e9f4", "#4b536b", 0), ("#f98451", "#792b25", 3),
    ("#f1bc64", "#87501d", 0), ("#8d9ef0", "#30376b", 3),
)


def currency(value):
    return f"${value:,.0f}"


def clave_admin_valida(valor):
    return compare_digest(valor.encode(), current_app.config["ADMIN_PASSWORD"].encode())


def admin_required(f):
    @wraps(f)
    def vista_protegida(*args, **kwargs):
        if request.blueprint == "api":
            esquema, _, clave = request.headers.get("Authorization", "").partition(" ")
            if esquema.lower() != "bearer" or not clave_admin_valida(clave):
                abort(401, description="Envía la clave de administración como token Bearer.")
        elif not session.get("admin"):
            flash("Inicia sesión para gestionar el inventario.", "aviso")
            return redirect(url_for("admin.login"))
        return f(*args, **kwargs)

    return vista_protegida


def _rueda(x):
    radios = "".join(
        f'<path transform="rotate({angulo})" d="M-5-5-10-25-3-29 5-6Z"/>'
        for angulo in range(0, 360, 45)
    )
    return f'''
    <g transform="translate({x} 223)">
      <circle r="50" fill="#14111b" stroke="#100c14" stroke-width="5"/>
      <circle r="44" fill="none" stroke="#403943" stroke-width="2"/>
      <circle r="35" fill="#15121b" stroke="#a99aa9" stroke-width="2"/>
      <circle r="26" fill="#403643"/>
      <path d="M17 11 22 17 10 24 6 18Z" fill="#f35a61"/>
      <g fill="url(#metal)">{radios}</g>
      <circle r="8" fill="#aaa0b2" stroke="#1b1524" stroke-width="3"/>
      <circle r="2" fill="#fdf0ff"/>
    </g>'''


def _ilustracion(estilo):
    claro, oscuro, perfil = PALETAS[estilo % len(PALETAS)]
    carroceria, luneta, parabrisas = PERFILES[perfil]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 300">
  <defs>
    <linearGradient id="pintura" x2=".22" y2="1">
      <stop stop-color="#fff5f4"/><stop offset=".29" stop-color="{claro}"/>
      <stop offset=".57" stop-color="{claro}"/><stop offset="1" stop-color="{oscuro}"/>
    </linearGradient>
    <linearGradient id="cristal" x2=".1" y2="1">
      <stop stop-color="#665568"/><stop offset=".46" stop-color="#292333"/><stop offset="1" stop-color="#120f1b"/>
    </linearGradient>
    <linearGradient id="metal" x2=".3" y2="1">
      <stop stop-color="#f8ebf3"/><stop offset=".55" stop-color="#958597"/><stop offset="1" stop-color="#594b60"/>
    </linearGradient>
    <radialGradient id="sombra">
      <stop stop-color="#080508" stop-opacity=".85"/><stop offset="1" stop-color="#080508" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="silueta"><path d="{carroceria}"/></clipPath>
  </defs>
  <ellipse cx="320" cy="263" rx="312" ry="33" fill="url(#sombra)"/>
  <path d="{carroceria}" fill="url(#pintura)" stroke="#1b1019" stroke-width="4" stroke-linejoin="round"/>
  <g clip-path="url(#silueta)">
    <path d="M46 187 154 162 380 155 554 170 591 190 400 177 155 178Z" fill="#ffefef" opacity=".34"/>
    <path d="M86 200Q235 172 451 185L572 198 439 194Q235 186 86 205Z" fill="{oscuro}" opacity=".72"/>
    <path d="M48 220 225 220 449 216 583 221 576 236 55 236Z" fill="#1c1320"/>
    <path d="M201 218 434 217 457 209 426 226 218 227Z" fill="{claro}" opacity=".67"/>
    <path d="M189 159 210 209 250 227M345 154 366 186 365 224" fill="none" stroke="#241524" stroke-opacity=".66" stroke-width="2"/>
    <path d="M216 181 304 176 270 184 230 191Z" fill="#fff5f5" opacity=".26"/>
    <path d="M303 169 327 168 326 172 305 174Z" fill="#2b1928"/>
    <path d="M54 181 109 172 102 184 53 193Z" fill="#46111e"/>
    <path d="M54 182 103 173 98 179 53 189Z" fill="#ff5376"/>
    <path d="M524 178 570 182 586 193 557 195 529 189Z" fill="#281928"/>
    <path d="M529 180 568 185 579 191 557 191 532 186Z" fill="#fff4e8"/>
    <path d="M541 204 588 201 590 218 554 219Z" fill="#17111d"/>
    <path d="M550 208 585 206M553 213 588 211" stroke="#65505f" stroke-width="1.5"/>
  </g>
  <path d="{luneta}" fill="url(#cristal)" stroke="#2b1d30" stroke-width="3"/>
  <path d="{parabrisas}" fill="url(#cristal)" stroke="#2b1d30" stroke-width="3"/>
  <path d="M362 150 379 144 391 147 386 155 365 157Z" fill="{oscuro}" stroke="#3b2637" stroke-width="2"/>
  <path d="M89 224a56 56 0 0 1 112 0m242 0a56 56 0 0 1 112 0" fill="#14111b" stroke="#3a2331" stroke-width="3"/>
  {_rueda(145)}
  {_rueda(499)}
</svg>'''


def generar_imagen(carpeta, nombre, estilo=0):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    for extension in (".jpg", ".jpeg", ".png", ".svg"):
        candidato = carpeta / (nombre + extension)
        if candidato.is_file():
            return candidato.name

    destino = carpeta / (nombre + ".svg")
    # El archivo definitivo aparece de una vez si arrancan dos procesos.
    with NamedTemporaryFile(dir=carpeta, delete=False) as temporal:
        temporal.write(_ilustracion(estilo).encode())
    try:
        Path(temporal.name).replace(destino)
    finally:
        Path(temporal.name).unlink(missing_ok=True)
    return destino.name
