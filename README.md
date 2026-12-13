# Legendary Motorsport

Reinterpretación de Legendary Motorsport para una presentación universitaria sobre Flask. Incluye ocho coches de GTA VI con capturas del juego, una cartera de demostración, un garaje por visitante, un panel de inventario y una API REST.

## Arranque

Usa Python 3.11 o posterior. Desde la raíz del repositorio, crea un entorno e instala las dependencias.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe legendary_gtavi\app.py
```

En macOS o Linux, ejecuta `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt` y `.venv/bin/python legendary_gtavi/app.py`. Si el entorno ya está activo, puedes ejecutar `python -m legendary_gtavi.app` desde la raíz o `python app.py` desde `legendary_gtavi/`.

Abre [el catálogo local](http://127.0.0.1:5000/). El servidor arranca en modo de depuración y SQLite se prepara en `instance/concesionario.sqlite3`. La actualización inicial archiva las fichas ficticias incluidas con la versión anterior y añade los ocho coches de GTA VI. Las altas de administración y el historial de garaje se conservan.

Las fichas enlazan con su registro en [GTA Town](https://gtatown.com/creators/data/vehicles). Las cinco puntuaciones se muestran en la escala del juego, sobre 10. Los importes de compra pertenecen a la simulación. Las fotos del Banshee, el Toros, el Windsor Drop y el Ganado se sirven desde `legendary_gtavi/static/img/subidas/`. Las fichas con capturas externas enlazan a su fuente y requieren conexión para cargar la imagen. Se consultó la [galería de Rockstar](https://www.rockstargames.com/VI/media/screenshots) y las [ventajas de GTA+](https://www.rockstargames.com/VI/gta-plus) para identificar las variantes de edición.

## Recorrido de la demo

1. Filtra el [catálogo](http://127.0.0.1:5000/) por categoría, precio máximo u orden. Abre una ficha técnica, elige la pintura y compra el vehículo con el saldo inicial de $5,000,000.
2. Abre [Mi garaje](http://127.0.0.1:5000/garaje). Cada vehículo mantiene su pintura, y la venta devuelve el 75 % del precio de compra. El botón de demostración restablece el saldo y conserva los vehículos adquiridos.
3. Entra en [Admin](http://127.0.0.1:5000/admin) con la clave local `vicecity2026`. Añade un vehículo con sus estadísticas y una imagen JPG o PNG opcional. Comprueba el alta en el catálogo y en la API. El botón **Retirar** elimina la ficha del catálogo y conserva las compras ya realizadas.
4. Abre [la documentación de la API](http://127.0.0.1:5000/api/v1/docs) y el enlace con un filtro de ejemplo.

`ADMIN_PASSWORD` permite cambiar la clave y `SECRET_KEY` permite configurar la firma de la sesión. Por defecto, la aplicación genera la clave de firma en `instance/session.key`. Las imágenes subidas se guardan en `legendary_gtavi/static/img/subidas/` y las solicitudes tienen un máximo de 5 MB.

## API REST

Ejecuta estos comandos con la aplicación en marcha. En Windows, usa `curl.exe` si `curl` es un alias de PowerShell.

```bash
curl 'http://127.0.0.1:5000/api/v1/vehiculos'
curl 'http://127.0.0.1:5000/api/v1/vehiculos?categoria=Super&orden=precio_asc&precio_max=3000000'
curl -i 'http://127.0.0.1:5000/api/v1/vehiculos/1'
curl -i 'http://127.0.0.1:5000/api/v1/vehiculos/999999'
```

Guarda este objeto como `vehiculo.json` para probar el alta.

```json
{
  "marca": "Marisma",
  "nombre": "Salina GT",
  "precio": 975000,
  "categoria": "Deportivos",
  "plazas": 2,
  "etiqueta": "Nuevo",
  "velocidad": 84,
  "aceleracion": 81,
  "frenada": 76,
  "manejo": 88,
  "descripcion": "Cupé de dos plazas con motor delantero."
}
```

```bash
curl -i --json '@vehiculo.json' -H 'Authorization: Bearer vicecity2026' 'http://127.0.0.1:5000/api/v1/vehiculos'
```

La respuesta `201 Created` incluye el objeto creado y una cabecera `Location`. Usa su ID en lugar de `9` en los comandos siguientes.

```bash
curl -i 'http://127.0.0.1:5000/api/v1/vehiculos/9'
curl -i -X DELETE -H 'Authorization: Bearer vicecity2026' 'http://127.0.0.1:5000/api/v1/vehiculos/9'
```

El filtro `orden` admite `recientes`, `precio_asc` y `precio_desc`. El alta exige marca, nombre, precio entero positivo, categoría, plazas entre 1 y 8, las cuatro estadísticas entre 0 y 100 y descripción. La etiqueta es opcional. Las escrituras requieren la clave de administración como token Bearer. Un cuerpo mal formado devuelve `400`, un tipo de contenido incompatible devuelve `415` y un ID ausente devuelve `404`.

## Ejemplos básicos

Con el entorno activo, ejecuta un script a la vez desde la raíz. Cada uno sirve en `http://127.0.0.1:5000`. Detén el proceso anterior con Ctrl+C antes de arrancar otro.

| Comando | Qué probar |
| --- | --- |
| `python ejemplos_basicos/01_rutas_y_parametros.py` | `/` enlaza a `/vehiculos/strada?vista=breve`. Quita la consulta para ver la ficha completa. |
| `python ejemplos_basicos/02_plantillas_jinja.py` | Compara `/` con `/?vacio=1` para mostrar el bucle y el condicional. |
| `python ejemplos_basicos/03_formularios_post.py` | Envía un nombre en `/` y observa la redirección 303 a `/saludo`. |
| `python ejemplos_basicos/04_sesiones_y_decoradores.py` | Visita `/sala` antes y después de activar el pase en `/`. |
| `python ejemplos_basicos/05_api_rest_json.py` | Usa `GET /vehiculos`, `GET /vehiculos/999` y `POST /vehiculos` con `{"nombre":"Salina GT"}`. |

## Cómo se organiza

- `legendary_gtavi/app.py` contiene la Application Factory y registra los cuatro Blueprints, el filtro `currency`, los controladores de errores y el context processor.
- `legendary_gtavi/models.py` define `Vehiculo`, `Compra` y la cartera. La cookie de sesión identifica al visitante y la base de datos conserva el saldo y las compras. Las plantillas reciben `session['saldo']` y `session['garaje']` durante la petición.
- `legendary_gtavi/blueprints/` separa la tienda, el garaje, la administración y la API. Las operaciones de compra y venta actualizan el garaje y la cartera dentro de una transacción.
- `legendary_gtavi/templates/` y `legendary_gtavi/static/` contienen las vistas Jinja, la hoja de estilos y las ilustraciones locales.
