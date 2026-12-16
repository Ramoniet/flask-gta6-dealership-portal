# Legendary Motorsport — GTA VI Dealership Portal

Aplicación web *full-stack* y **API REST** desarrollada en **Python (Flask)** que reimagina el icónico concesionario *Legendary Motorsport* ambientado en el universo de **Grand Theft Auto VI** (Vice City, Leonida).

Concebido originalmente como proyecto técnico para una ponencia universitaria sobre arquitectura web en Flask, el sistema combina una interfaz *Dark Luxury* con lógica transaccional completa: catálogo filtrable en tiempo real, cartera virtual persistente por sesión, garaje personalizable con reventa dinámica, panel de administración protegido y documentación interactiva de endpoints.

### Características principales

* **Catálogo interactivo de GTA VI:** Ficha técnica de 8 vehículos con estadísticas oficiales sobre escala 10, filtrado multicriterio (categoría, presupuesto máximo, ordenación) y selección de pintura previa a la compra.
* **Sistema económico y garaje por visitante:** Gestión de saldo inicial ($5,000,000) y flota adquirida mediante sesiones firmadas y persistencia relacional con transacciones atómicas (compra y reventa al 75 %).
* **Panel de administración protegido:** Alta y retirada de vehículos en el inventario con validación de dominio, subida segura de imágenes y protección contra CSRF.
* **API RESTful (`/api/v1`):** Endpoints JSON para consulta, filtrado y gestión CRUD de vehículos con autenticación *Bearer Token*, códigos de estado HTTP semánticos, manejo centralizado de errores y colección de pruebas en **Postman**.
* **Arquitectura modular y despliegue Cloud:** Estructurado bajo el patrón *Application Factory* con *Blueprints* independientes (`shop`, `garage`, `admin`, `api`), ORM con **SQLAlchemy** y adaptado para despliegue *serverless* en **Vercel**.
## Cómo ejecutar la aplicación en local

Necesitas Python 3.11 o posterior. Abre PowerShell en la raíz del repositorio, donde está `requirements.txt`.

### Windows (PowerShell)

La primera vez, crea el entorno virtual e instala las dependencias. El comando usa Python 3.13. Si tienes otra versión compatible, cambia `-3.13` por la que tengas instalada. Puedes consultar las versiones con `py -0p`.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para iniciar la aplicación, ejecuta este comando. En los siguientes arranques basta con repetir este paso.

```powershell
.\.venv\Scripts\python.exe legendary_gtavi\app.py
```

### macOS y Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python legendary_gtavi/app.py
```

Si el entorno ya está activo, también puedes ejecutar `python -m legendary_gtavi.app` desde la raíz o `python app.py` desde `legendary_gtavi/`.

Abre el catálogo local en el navegador. Deja la terminal abierta mientras uses la aplicación y pulsa **Ctrl+C** para detenerla. [Abrir el catálogo local](http://127.0.0.1:5000/)

El servidor arranca en modo de depuración y SQLite se prepara en `instance/concesionario.sqlite3`. La actualización inicial archiva las fichas ficticias incluidas con la versión anterior y añade los ocho coches de GTA VI. Las altas de administración y el historial de garaje se conservan.

Las fichas enlazan con su registro en [GTA Town](https://gtatown.com/creators/data/vehicles). Las cinco puntuaciones se muestran en la escala del juego, sobre 10. Los importes de compra pertenecen a la simulación. Las ocho fotos del catálogo se sirven desde `legendary_gtavi/static/img/subidas/` y pueden verse sin internet. Las fichas con capturas descargadas conservan el enlace a su fuente, como la [galería de Rockstar](https://www.rockstargames.com/VI/media/screenshots) o las [ventajas de GTA+](https://www.rockstargames.com/VI/gta-plus).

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
