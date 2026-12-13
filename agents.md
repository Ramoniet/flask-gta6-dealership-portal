# Legendary Motorsport

Guía técnica del repositorio. Legendary Motorsport es una aplicación de demostración en Flask inspirada en los concesionarios de GTA. Los visitantes pueden explorar coches de GTA VI, comprarlos con un saldo simulado, elegir la pintura y venderlos desde su garaje. El panel de administración y la API REST comparten el mismo inventario.

## Tecnologías y arranque

- Python 3.11 o posterior, Flask 3.1 y Flask-SQLAlchemy 3.1. El archivo `requirements.txt` declara las dos dependencias directas. SQLAlchemy, Werkzeug y Jinja se instalan como dependencias transitivas.
- SQLite conserva el catálogo, las carteras y las compras. Jinja renderiza HTML en el servidor. La interfaz utiliza CSS y JavaScript nativo, con iconos SVG locales. El proyecto funciona sin un paso de compilación de frontend.

Desde la raíz del repositorio en PowerShell, ejecuta cada comando en su propia línea. Los dos primeros preparan el entorno y el último inicia la aplicación.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe legendary_gtavi\app.py
```

La entrada directa arranca Flask en modo de depuración en `http://127.0.0.1:5000/`. Con el entorno activo, también se puede iniciar con `python -m legendary_gtavi.app` desde la raíz. Ctrl+C detiene el servidor.

## Estructura

| Ruta | Responsabilidad |
| --- | --- |
| `legendary_gtavi/app.py` | `create_app(test_config=None)` configura Flask, registra los cuatro Blueprints, prepara los archivos de instancia, registra filtros de Jinja y define hooks, errores y el servicio de imágenes subidas. |
| `legendary_gtavi/config.py` | Configuración de SQLite, sesión, administración, archivos y saldo inicial. |
| `legendary_gtavi/models.py` | Modelos `Vehiculo`, `Cartera` y `Compra`, inicialización de SQLite, filtros, validación y operaciones del garaje. |
| `legendary_gtavi/catalogo_gta.py` | Fichas iniciales, puntuaciones, fuentes, coche de portada y correspondencias con las ocho fotos locales. |
| `legendary_gtavi/utils.py` | Decorador `admin_required`, comparación de clave, paleta de pintura, formato de moneda y generación del SVG de reserva. |
| `legendary_gtavi/blueprints/` | `shop.py` sirve el catálogo y la compra, `garage.py` gestiona el garaje, `admin.py` administra el inventario y `api.py` expone el contrato JSON. |
| `legendary_gtavi/templates/` | `base.html` define la navegación, el saldo, los mensajes, el pie y las macros. Las vistas son `index.html`, `detalle.html`, `garaje.html`, `admin.html`, `api_docs.html` y `error.html`. |
| `legendary_gtavi/static/` | `css/style.css` contiene el diseño compartido, `img/iconos.svg` el conjunto de iconos, `img/subidas/` las imágenes locales y `js/imagen-admin.js` la vista previa del formulario. |
| `ejemplos_basicos/` | Cinco aplicaciones independientes para enseñar rutas, Jinja, formularios, sesiones y API. |
| `README.md` | Guía de arranque, recorrido de demostración y ejemplos de `curl`. |

## Rutas web

| Método | Ruta | Comportamiento |
| --- | --- | --- |
| GET | `/` | Catálogo, filtros y portada del Grotti Cheetah ’95. |
| GET | `/vehiculo/<int:id>` | Ficha con imagen, especificaciones y selector de pintura. |
| POST | `/vehiculo/<int:id>` | Compra con el color elegido. Una compra correcta redirige al garaje con 303. |
| GET | `/garaje` | Coches comprados por el visitante y valor de reventa. |
| POST | `/garaje/vender/<int:compra_id>` | Vende la compra de ese visitante y abona el 75 % del precio de compra. |
| POST | `/garaje/recargar` | Restablece el saldo de demo y conserva los coches del garaje. |
| GET / POST | `/admin/login` | Muestra el formulario o valida la clave. |
| POST | `/admin/logout` | Cierra la sesión administrativa. |
| GET | `/admin` | Muestra el formulario de alta y el inventario. Requiere sesión administrativa. |
| POST | `/admin` | Crea un vehículo mediante un formulario multipart con imagen opcional. Requiere sesión administrativa. |
| POST | `/admin/borrar/<int:id>` | Retira un coche del catálogo. Requiere sesión administrativa. |
| GET | `/static/<path:filename>` | Sirve CSS, JavaScript, iconos y otros recursos del directorio estático. |
| GET | `/static/img/subidas/<path:archivo>` | Sirve las fotos del catálogo y los archivos subidos desde su carpeta correspondiente. |

## API REST

| Método | Ruta | Respuesta correcta |
| --- | --- | --- |
| GET | `/api/v1/vehiculos` | 200 con una lista JSON de vehículos activos. |
| GET | `/api/v1/vehiculos/<int:id>` | 200 con un vehículo. Devuelve 404 para un ID ausente o archivado. |
| POST | `/api/v1/vehiculos` | 201 con el vehículo nuevo y la cabecera `Location`. Recibe un objeto JSON y asigna la ilustración genérica. |
| DELETE | `/api/v1/vehiculos/<int:id>` | 200 con el ID eliminado y un mensaje. |
| GET | `/api/v1/docs` | 200 con la documentación HTML y ejemplos. |

El catálogo web y el listado JSON usan `consultar_catalogo()`. Admiten `categoria`, `precio_max` inclusivo y `orden` con los valores `recientes`, `precio_asc` y `precio_desc`. El orden inicial y los empates usan ID descendente. Un filtro inválido genera un mensaje y el catálogo completo en la web, o un error 400 en la API.

El alta web y la API reutilizan `validar_vehiculo()`. Son obligatorios `marca`, `nombre`, `descripcion`, una categoría admitida, un precio entero de 1 a 999 999 999, plazas de 1 a 8 y las cuatro estadísticas `velocidad`, `aceleracion`, `frenada` y `manejo` entre 0 y 100. `etiqueta` es opcional. Las categorías disponibles son Super, Deportivos, Clásicos, Muscle, Cupés, SUV y Todoterrenos.

Las escrituras de la API se autentican con `Authorization: Bearer <clave>`, usando la misma clave configurada para el panel. Un error de autenticación devuelve 401 con `WWW-Authenticate: Bearer`. Los errores bajo `/api/` usan el objeto JSON `{"error":"mensaje","codigo":400}` con su código HTTP correspondiente. Las rutas web muestran `error.html`. Un fallo interno revierte la sesión de base de datos.

## Datos, sesión y operaciones

- `Vehiculo` contiene la marca, el modelo, el precio de demo, la categoría, las plazas, la etiqueta, la imagen, la descripción y las estadísticas. `ficha_gta_id` enlaza con `FICHAS_GTA`. Las fichas archivadas quedan fuera del listado y de la búsqueda por ID.
- `Cartera` guarda el saldo por identificador de propietario. El primer acceso muestra un saldo de $5,000,000 y un garaje vacío. La cartera se crea al comprar o recargar.
- `Compra` vincula un propietario con el ID del vehículo y conserva el modelo, el precio, la imagen y la pintura que tenía al comprarlo. Así, retirar una ficha del catálogo permite seguir mostrando y vendiendo las compras previas.
- La compra descuenta el importe solo cuando hay saldo suficiente y guarda el coche en la misma transacción. La venta elimina la compra del propietario y abona `precio * 75 // 100` en la misma transacción. La recarga fija el saldo inicial, incluso si el visitante ya tiene coches.
- La sesión firmada contiene el identificador aleatorio del visitante, el token CSRF y, tras iniciar sesión en el panel, el indicador administrativo. El procesador de contexto consulta SQLite y expone `saldo`, `garaje` y `total_garaje` a Jinja. Los datos del garaje y del saldo se quitan de la sesión antes de firmar la cookie.
- Los formularios POST fuera de `/api/` usan `token()` para enviar el campo CSRF y el hook de Flask lo valida contra la sesión. La entrada y la salida administrativa renuevan el token en la siguiente vista. Las escrituras de la API usan el token Bearer.
- `seed_database()` prepara las tablas y ejecuta la carga inicial con un bloqueo de escritura de SQLite. La versión `PRAGMA user_version = 1` registra la migración que archiva las ocho fichas ficticias antiguas e incorpora la selección de GTA VI. Los reinicios conservan las altas, las bajas y las compras existentes.

## Catálogo de GTA VI y fotos

La selección inicial contiene **Grotti Cheetah ’95**, **Annis Venturas BLVD Elegy ’90**, **Bravado Banshee**, **Vapid Dominator Buggy ’67**, **Vapid Stanier ’55**, **Pegassi Toros**, **Buckingham Windsor Drop** y **Vapid Ganado ’70**. La portada muestra el Cheetah. Las fichas enlazan con su fuente de datos en GTA Town.

Las fichas iniciales muestran las cinco puntuaciones del juego sobre 10. En la API están en `gta_vi.estadisticas`, junto con la escala, la tracción y las fuentes. Los campos históricos de rendimiento mantienen la escala de 100 para los valores disponibles. Las plazas sin confirmar, la tracción desconocida y la frenada de las fichas GTA aparecen como `null` donde corresponda. Los precios de estos coches pertenecen a la simulación.

| Vehículo | Foto local en `legendary_gtavi/static/img/subidas/` |
| --- | --- |
| Bravado Banshee | `gta-6-bravado-banshee-location-where-find.png` |
| Pegassi Toros | `Pegassi_Toros_.png` |
| Buckingham Windsor Drop | `buckingham-windsor-drop-cinematic.png` |
| Vapid Ganado ’70 | `Vapid-Ganado-Retro-Build.png` |
| Grotti Cheetah ’95 | `grotti-cheetah-95.jpg` |
| Annis Venturas BLVD Elegy ’90 | `venturas-blvd-elegy.jpg` |
| Vapid Dominator Buggy ’67 | `vapid-dominator-buggy-67.jpg` |
| Vapid Stanier ’55 | `vapid-stanier-55.jpg` |

`imagen_catalogo()` resuelve las URL originales a estas fotos al renderizar o serializar. Esto también actualiza la imagen visible de las compras antiguas que guardaron la referencia original. La portada y las ocho fichas sirven las fotos sin internet. Las fichas con capturas descargadas conservan su enlace de atribución. `utils.py` genera `catalogo-generico.svg` como ilustración para las altas sin foto.

El alta administrativa acepta JPG y PNG. El backend normaliza el nombre con `secure_filename`, comprueba la extensión y la firma del archivo y añade un UUID para evitar colisiones. Si falla el alta, revierte la transacción y quita el archivo recién escrito. Las fotos precargadas se incluyen mediante excepciones en `.gitignore`. Las subidas de ejecución y `instance/` se excluyen del repositorio.

## Interfaz

- El diseño usa una paleta violeta, rosa y cálida, tarjetas adaptables y controles compartidos. El encabezado muestra la identidad del portal, el saldo y la navegación a Catálogo, Mi garaje y Admin.
- Los selectores de filtros y administración son controles HTML nativos con estilos compartidos. Los navegadores compatibles aplican estilos al menú desplegado mediante `appearance: base-select`.
- Los iconos de navegación y acciones salen de `img/iconos.svg` mediante la macro `icono()`. Los botones conservan sus etiquetas de texto.
- El selector de foto del panel conserva su entrada de archivo nativa y usa JavaScript para añadir nombre, tamaño, miniatura y botones de cambio y retirada. La vista previa se crea con una URL temporal del archivo local. La subida ocurre al guardar el vehículo.
- Los filtros Jinja `currency` e `imagen_catalogo` dan formato monetario y eligen el recurso de imagen. Las macros de `base.html` centralizan los iconos, las imágenes y el campo CSRF.

## Configuración y comprobaciones

| Ajuste | Uso y valor inicial |
| --- | --- |
| `DATABASE_URL` | Variable de entorno para la URI. El valor inicial es `sqlite:///concesionario.sqlite3`, resuelto en `instance/`. La inicialización y las operaciones usan funciones de SQLite. |
| `SECRET_KEY` | Variable de entorno para firmar la sesión. Con el valor predeterminado se genera y se reutiliza `instance/session.key`. |
| `ADMIN_PASSWORD` | Variable de entorno para la clave del panel y el token de escritura. El README documenta la clave de demostración. |
| `UPLOAD_FOLDER` | Configuración de Flask para subidas de administración. La carpeta predeterminada es `legendary_gtavi/static/img/subidas/`. Puede sustituirse en la factoría para pruebas. |
| `MAX_CONTENT_LENGTH` | Límite de 5 MiB por solicitud, incluido el formulario multipart. |
| `SALDO_INICIAL` | 5 000 000 unidades de la moneda de demostración. |

Para comprobar cambios sin afectar al inventario local, se puede usar `create_app()` con `TESTING=True`, una URI `sqlite://`, una clave de prueba y una carpeta temporal para subidas. `app.test_client()` permite probar las rutas sin arrancar el servidor. Antes de probar POST web, abre una vista que renderice un formulario para obtener el token CSRF del cliente. Comprueba catálogo, filtros, compra, reventa, alta con imagen y errores JSON según la zona que cambies.

Los ejemplos básicos cubren rutas y parámetros (`01`), Jinja (`02`), formularios y redirecciones (`03`), sesiones y decoradores (`04`) y API JSON (`05`). Cada uno se ejecuta por separado en el puerto 5000.
