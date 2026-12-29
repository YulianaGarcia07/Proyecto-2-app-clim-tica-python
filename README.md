# CLIMEGREEN — Sistema de Monitorización Climática Urbana

![Estado](https://img.shields.io/badge/estado-MVP-yellow) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Tests](https://img.shields.io/badge/tests-pytest-green)

Aplicación (MVP) desarrollada para el **Departamento de Resiliencia Urbana y Smart City** del Ayuntamiento. Permite a los técnicos de distrito digitalizar las mediciones meteorológicas manuales de parques históricos y huertos urbanos, validar la calidad de los datos, almacenarlos de forma persistente en JSON sin pérdida de información y activar alertas tempranas para los departamentos de Obras y Movilidad.

La misma lógica de negocio se ofrece en tres interfaces: **consola (CLI)**, **interfaz gráfica de escritorio (Tkinter)** e **interfaz web (Flask)**, esta última desplegable en Render.

---

## Novedades recientes

- **Registro en consola campo a campo:** cada dato se valida en el momento de introducirlo. Si es inválido, el error indica qué campo corregir y qué formato o rango se admite, y se vuelve a pedir solo ese campo, conservando los ya introducidos.
- **Selector de zona numerado en la CLI:** las zonas válidas (Centro, Norte, Sur, Este y Oeste) se muestran como lista numerada y se eligen por su número, sin teclear el nombre.
- **Menú posterior al registro:** tras cada intento de guardado, la consola ofrece **1) Registrar otra medición** o **2) Volver al menú principal**, con validación de la opción elegida.
- **Confirmación de guardado fiable:** el aviso «Registro guardado correctamente» solo aparece si la medición se ha persistido. Un duplicado (misma fecha, zona y fuente) o un error de escritura se informan como no guardados.
- **Exploración de la API de AEMET:** el cuaderno `notebooks/pruebas_aemet.ipynb` prueba la API de AEMET OpenData con Pandas (descarga de estaciones, filtrado por provincia, EDA y visualización) como paso previo a integrar datos oficiales. Todavía no está conectado a la aplicación.

---

## Características principales

| # | Característica | Descripción |
|:-:|---|---|
| 1 | **Tres interfaces** | Consola (`climegreen`), escritorio Tkinter (`climegreen-gui`) y web Flask (`climegreen-web`) sobre la misma lógica de validación, alertas y persistencia. |
| 2 | **Registro guiado y validado** | Captura de fecha (`DD/MM/AAAA`, no futura), zona, temperatura (°C), humedad (%), viento (km/h) y lluvia (mm). En consola cada campo se valida al introducirlo y solo se repite el campo erróneo; los decimales admiten coma o punto. |
| 3 | **Prevención de duplicados** | Si ya existe una medición para la misma fecha, zona y fuente, el nuevo registro se rechaza y no se guarda; nunca sobrescribe el histórico. Un registro manual y uno automático del mismo día y zona pueden coexistir. |
| 4 | **Persistencia segura en JSON** | Lee el histórico (`data/processed/datos.json`) y añade registros sin borrar los anteriores. La escritura es atómica (fichero temporal + reemplazo) y conserva una copia de seguridad `datos.json.bak`. |
| 5 | **Alertas tempranas** | Evalúa automáticamente umbrales de riesgo amarillo, naranja y rojo por calor, viento y lluvia, y muestra la alerta más alta de cada variable. |
| 6 | **Consulta con filtros** | En GUI y web: filtro por zona, por fecha y «solo alertas», con filas coloreadas según la severidad (amarilla, naranja o roja) y detalle de alertas del registro seleccionado. La web pagina los resultados de 12 en 12. |
| 7 | **Estadísticas por período** | Medias de temperatura, humedad, viento y lluvia agrupadas por día, semana ISO, mes o año, con filtro opcional por zona y número de registros por período. Disponibles en la pestaña «Estadísticas» de la GUI y en la página `/estadisticas` de la web. |
| 8 | **Importación y exportación CSV** | La GUI importa mediciones desde CSV y exporta las estadísticas a CSV; la web exporta mediciones (`/export/mediciones`) y estadísticas (`/export/estadisticas`) en CSV compatible con Excel. |
| 9 | **Dataset de prueba** | Histórico simulado de Madrid 2025 (1.825 registros, 365 por zona) en CSV, convertible a JSON con `scripts/convert_dataset.py`. |
| 10 | **Exploración AEMET** | Cuaderno Jupyter con Pandas para explorar la API de AEMET OpenData (estaciones, provincias, EDA y gráficos), aún sin integrar en la aplicación. |
| 11 | **Despliegue web** | `render.yaml` publica la interfaz Flask con Gunicorn en Render (plan gratuito, almacenamiento efímero). |
| 12 | **Pruebas unitarias** | 31 tests con pytest que verifican validaciones, alertas, persistencia y el registro en consola (validación campo a campo, duplicados y errores de guardado). |

---

## Esquema de datos e interfaces (acuerdo del equipo)

Acuerdo de la tarea #5 (Sprint 0, Oscar + Willy). Si no está en el repo, no
está acordado: cualquier cambio de este esquema o de estas interfaces se
propone en un PR que actualice esta sección y avisa a la persona dueña del
módulo afectado.

### Esquema normalizado de una medición

Toda medición, venga de entrada manual (CLI, GUI, web), del dataset o de una
API externa, se normaliza a un único registro JSON con claves en inglés y
unidades fijas:

```json
{
  "date": "2025-03-05",
  "zone": "Centro",
  "temperature": 18.4,
  "humidity": 55.0,
  "wind": 22.5,
  "rain": 0.0,
  "source": "manual"
}
```

| Campo | Tipo | Unidad / formato | Regla |
|---|---|---|---|
| `date` | `str` | `AAAA-MM-DD` | **Fecha única al guardar** (ver decisión siguiente). No futura. |
| `zone` | `str` | — | Solo una de `VALID_ZONES`: Centro, Norte, Sur, Este, Oeste. |
| `temperature` | `float` | °C | −20.0 a 50.0. |
| `humidity` | `float` | % | 0.0 a 100.0. |
| `wind` | `float` | km/h | 0.0 a 150.0. OpenWeatherMap lo entrega en m/s (`wind.speed`); se convierte a km/h multiplicando por 3.6 antes de guardar. |
| `rain` | `float` o `null` | mm | ≥ 0.0. `0.0` significa «no llovió»; `null` significa «sin dato» (OpenWeatherMap omite el bloque `rain` si no llueve) y nunca debe guardarse como `0`. |
| `source` | `str` | — | Fuente del registro: `manual` para entrada manual y `openweather` para el registro automático. Los registros históricos sin este campo se interpretan como `manual` sin modificarlos. |

Reglas del esquema:

- La clave de identidad de un registro es la terna (`date`, `zone`, `source`):
  no puede haber dos mediciones de la misma zona, día y fuente; el duplicado
  se rechaza. Sí pueden coexistir un registro manual y uno automático del
  mismo día y zona para poder compararlos.
- Los números se guardan como números JSON (punto decimal), nunca como texto.
- No se añaden campos nuevos sin acordarlo en esta sección.

### Decisión: fecha única `AAAA-MM-DD` al guardar

- **Al guardar**, la fecha se persiste siempre en ISO `AAAA-MM-DD`, venga de
  donde venga: entrada manual, CSV o API (el `dt` Unix UTC de OpenWeatherMap
  se convierte a la fecha en zona horaria Europe/Madrid).
- **Al mostrar o pedir** en las interfaces se puede usar `DD/MM/AAAA`, que es
  el formato familiar para el usuario, pero se convierte a ISO antes de
  persistir.
- Estado actual: el dataset ya guarda ISO, pero CLI, GUI y web aún persisten
  `DD/MM/AAAA`; la lectura tolera ambos formatos mientras se aplica la
  decisión. La migración del código y del histórico existente es una tarea
  posterior a este acuerdo, no parte de la #5.

### API externa seleccionada: OpenWeatherMap

La API elegida por el equipo para trabajar los datos del proyecto es
**OpenWeatherMap** (decisión de Oscar y Willy en la tarea #5, que sustituye a
la selección de Open-Meteo registrada en las dailies del 21 y 22 de diciembre
de 2026; AEMET también se probó en el Sprint 0). Se usa el endpoint gratuito
`/data/2.5/weather` con `units=metric` y `lang=es`, probado en la tarea #4.
La clave se guarda solo en el `.env` local como `OPENWEATHER_API_KEY`, nunca
en el repositorio. Límites del plan gratuito: 60 llamadas/minuto y
1.000.000 llamadas/mes; se recomienda no repetir la petición de la misma
ubicación antes de 10 minutos y apoyarse en la caché local. Errores a
controlar: `401` clave inválida o aún no activada, `404` ciudad o parámetros
erróneos y `429` límite superado.

Mapeo de normalización previsto (tareas #8 cliente API y #9 normalización):

| Campo del esquema | Campo OpenWeatherMap | Transformación |
|---|---|---|
| `date` | `dt` | Unix UTC → fecha `AAAA-MM-DD` en Europe/Madrid |
| `temperature` | `main.temp` | Directa (°C con `units=metric`) |
| `humidity` | `main.humidity` | Directa (%) |
| `wind` | `wind.speed` | m/s → km/h (× 3.6) |
| `rain` | `rain.1h` (o `rain.3h`) | Directa (mm); si el bloque `rain` no viene, `null`, nunca `0` |

La `zone` no viene de la API: cada zona del proyecto se asocia a una ciudad y
unas coordenadas fijas en `config.json` (tarea #7), junto con la URL base de
OpenWeatherMap y los umbrales de alerta de cada zona. La clave nunca va en
`config.json`: se carga desde el `.env` local con `get_api_key()` y, si
falta, la app muestra un error claro indicando cómo crear el `.env` a partir
de `.env.example`.

### Interfaces entre módulos

Contratos públicos acordados. Cambiar una firma (nombre, parámetros o
retorno) exige actualizar esta tabla en el mismo PR y avisar a quien consume
el módulo.

| Módulo | Interfaz | Contrato |
|---|---|---|
| `config.py` | `VALID_ZONES`, `JSON_PATH`, `CSV_PATH`, `load_config() -> dict`, `zone_names() -> list[str]`, `get_zone(name) -> dict`, `get_api_key() -> str`, `get_api_config() -> dict`, `ConfigError` | `VALID_ZONES` se lee de `config.json` en la raíz (zonas, ciudad, coordenadas, umbrales y URL base); si falta o es inválido, se usan las zonas por defecto. `get_api_key()` carga `OPENWEATHER_API_KEY` desde el `.env` local y lanza `ConfigError` con la solución si falta. `get_api_config()` devuelve el diccionario con `base_url` y `api_key` que espera el cliente API. |
| `logging_config.py` | `log_api_request(zone, status, latency, ok, error=None, log_dir="logs") -> Path` | Añade una línea a `logs/api.log` con fecha/hora, zona, código HTTP o `sin_respuesta`, latencia en ms y `OK`/`ERROR`. Nunca registra la clave ni la URL completa. |
| `api_client.py` | `fetch_weather(zone, config) -> dict`, `WeatherAPIError` | Consulta OpenWeatherMap por nombre de ciudad con timeout y `User-Agent`; ante timeout o error temporal (429/5xx) reintenta máximo dos veces con pausa creciente (1 y 2 s), sin reintentar errores que no se arreglan solos (401/403/404) ni la falta de conexión. Devuelve el JSON crudo y convierte los errores HTTP y de red en `WeatherAPIError`. |
| `normalization.py` | `normalize_weather(payload, zone_name) -> dict`, `NormalizationError` | Convierte la respuesta de OpenWeatherMap al esquema interno: fecha ISO en hora local, viento de m/s a km/h, lluvia ausente como `None` y `source` `openweather`. Campo obligatorio ausente o tipo incorrecto: `NormalizationError` con el campo que falta. |
| `validations.py` | `validate_date(str) -> bool`, `validate_zone(str, list) -> bool`, `validate_temperature/humidity/wind/rain(valor) -> bool` | Devuelven `True`/`False`, nunca lanzan por un dato inválido. |
| `storage.py` | `load_data(path) -> list[dict]`, `save_data(path, data) -> None`, `add_record(data, record) -> bool`, `save_record(path, record) -> bool`, `filter_by_zone(data, zone=None) -> list[dict]` | `add_record` y `save_record` devuelven `False` si es duplicado (fecha+zona+fuente) y no modifican la lista ni el fichero. `save_record` añade al histórico sin borrarlo y no sobrescribe un JSON corrupto. `save_data` escribe de forma atómica y deja copia `.bak`. |
| `alerts.py` | `evaluate_alerts(temperature, wind, rain) -> list[str]`, `evaluate_record(record) -> list[str]`, `format_alert_block(alerts, zone=None) -> str` | Lista vacía = sin alertas; como máximo una alerta por variable, la de mayor nivel. Los registros automáticos usan los mismos umbrales que los manuales; si OpenWeather no informa la lluvia (`rain=None`), esa regla se omite sin inventar un cero y se evalúan temperatura y viento. |
| `stats.py` | `calculate_averages(records, period, zone=None) -> dict`, `print_averages(averages) -> None` | `period` ∈ `daily`, `weekly`, `monthly`, `yearly`; medias redondeadas a 2 decimales con `count` de registros; los registros inválidos se excluyen. |
| `ingestion.py` | `run_automatic_ingestion(...) -> dict` | Recorre las zonas de `config.json`, pide datos a OpenWeather, normaliza con `normalize_weather(payload, zone_name)`, guarda sin duplicados, muestra alertas y devuelve el resumen de guardados, duplicados, desde caché y errores. Un fallo en una zona no detiene las demás; si OpenWeather no responde, se avisa y se enseña el último registro guardado de la zona desde el JSON histórico como caché. |
| `cli.py` / `gui.py` / `web.py` | `run_console()`, `launch_app()`, `create_app() -> Flask` / `run_web()` | Puntos de entrada `climegreen`, `climegreen-gui` y `climegreen-web`. Las tres interfaces consumen los mismos módulos; ninguna duplica validación, alertas ni persistencia. |

### Origen, atribución y qué se reutiliza

Este proyecto parte de **CLIMEGREEN**
([unternehmer-uhm/climegreen](https://github.com/unternehmer-uhm/climegreen),
licencia MIT), elegido como base en el Sprint 0. Se reutilizan su estructura
*src-layout*, los módulos `validations`, `storage`, `alerts`, `config`,
`cli`, `gui`, `web` y `stats`, el dataset de prueba, los tests y la
documentación inicial, que el equipo va adaptando y ampliando (registro campo
a campo en la CLI, exploración de APIs meteorológicas y normalización al
esquema anterior). La licencia MIT original se respeta: el aviso de copyright
y el texto de la licencia se conservan en `LICENSE`.

---

## Estructura del proyecto

```text
Proyecto-2-app-clim-tica-python/
├── data/
│   ├── raw/                   # Dataset original (CSV)
│   └── processed/             # JSON generado (no versionado)
├── notebooks/
│   └── pruebas_aemet.ipynb    # Exploración de la API de AEMET con Pandas
├── scripts/
│   └── convert_dataset.py     # Conversión del dataset CSV a JSON
├── src/
│   └── climegreen/            # Paquete principal (src-layout)
│       ├── __init__.py
│       ├── alerts.py          # Umbrales y evaluación de alertas
│       ├── api_client.py      # Cliente HTTP de OpenWeatherMap
│       ├── cli.py             # Interfaz de consola (registro campo a campo)
│       ├── config.py          # Configuración externa: config.json y .env
│       ├── gui.py             # Interfaz gráfica Tkinter (mediciones y estadísticas)
│       ├── logging_config.py  # Log seguro de peticiones HTTP
│       ├── ingestion.py       # Ingesta automática por zonas con resumen
│       ├── normalization.py   # Respuesta de la API al esquema interno
│       ├── stats.py           # Medias por día, semana, mes y año
│       ├── storage.py         # Persistencia JSON, filtros y duplicados
│       ├── validations.py     # Validación de fecha, zona y rangos numéricos
│       ├── web.py             # Interfaz web Flask y exportación CSV
│       ├── static/
│       │   └── styles.css     # Estilos de la interfaz web
│       └── templates/
│           ├── index.html     # Web: registro y consulta de mediciones
│           └── statistics.html # Web: estadísticas por período
├── tests/                     # Pruebas unitarias con pytest
│   ├── test_alerts.py
│   ├── test_cli.py
│   ├── test_api_client.py
│   ├── test_api_normalization_mock.py
│   ├── test_config.py
│   ├── test_ingestion.py
│   ├── test_normalization.py
│   ├── test_storage.py
│   ├── test_validations.py
│   └── test_logging_config.py
├── main.py                    # Lanzador compatible de la consola
├── pyproject.toml             # Paquete, entry points y configuración de pytest
├── render.yaml                # Despliegue de la web en Render (Gunicorn)
├── requirements.txt           # Dependencias externas del proyecto
├── config.json                # Zonas, ciudad, coordenadas, umbrales y URL base
├── .env.example               # Plantilla de variables de entorno (sin secretos)
├── CHANGELOG.md               # Historial de cambios
├── CONTRIBUTING.md            # Flujo de trabajo del equipo
├── dailies.md                 # Registro de dailies Scrum
├── retrospectivas.md          # Retrospectivas de sprint
└── README.md                  # Documentación del proyecto
```

---

## Requisitos e instalación

Requisitos mínimos:

- Python `3.10` o superior.
- `pip`, incluido con Python, o `uv` como gestor opcional.
- Tkinter instalado si se desea ejecutar la interfaz gráfica (`python3-tk` en
  Debian/Ubuntu/WSL).

### 1. Clonar el repositorio

```bash
git clone https://github.com/YulianaGarcia07/Proyecto-2-app-clim-tica-python.git
cd Proyecto-2-app-clim-tica-python
```

### 2. Opción A: despliegue con `uv`

`uv` es opcional. Si está instalado, `pyproject.toml` declara el proyecto y
sus dependencias, mientras que `uv.lock` fija las versiones exactas. `uv sync`
crea o actualiza automáticamente `.venv` y sincroniza el entorno.

Para producción, sin herramientas de desarrollo:

```bash
uv sync
```

Para desarrollo y pruebas, incluyendo `pytest`:

```bash
uv sync --extra dev
```

No es necesario activar manualmente `.venv`; `uv run` utiliza el entorno
sincronizado:

```bash
uv run pytest -q
uv run climegreen
uv run climegreen-gui
uv run climegreen-web
```

Si se desea activar el entorno explícitamente en Linux, WSL o macOS:

```bash
source .venv/bin/activate
```

En Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Opción B: despliegue estándar con `pip` y `venv`

Esta opción no requiere instalar `uv` y es suficiente para desarrollar y ejecutar
el proyecto. Crea siempre un entorno virtual aislado.

Para instalar el paquete y sus dependencias de ejecución:

```bash
python -m venv .venv
source .venv/bin/activate  # Linux, WSL o macOS
python -m pip install .
```

Para desarrollo y pruebas, instalar el extra `dev` en modo editable:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

En Windows PowerShell, activa el entorno con `.venv\Scripts\Activate.ps1`.

`requirements.txt` se conserva como alternativa para instalaciones basadas
exclusivamente en una lista de dependencias:

```bash
python -m pip install -r requirements.txt
```

Este flujo instala las dependencias, incluido `pytest`, pero no instala el
paquete `climegreen` en modo editable. Para importar el paquete desde otras
ubicaciones, usa `python -m pip install -e ".[dev]"`.

### Reglas de despliegue

- `pip` y `venv` son el flujo universal; no es necesario instalar `uv`.
- `uv sync --extra dev` y `uv sync` son el flujo equivalente para quienes
  trabajen con `uv`.
- Con `pip`, activa `.venv` y ejecuta los comandos mediante `python -m`.
- Con `uv`, usa `uv run <comando>` sin necesidad de activar `.venv`.
- No edites `uv.lock` manualmente; actualízalo con `uv lock` cuando cambien las
  dependencias.
- `pyproject.toml` debe versionarse siempre. `uv.lock` también debe versionarse
  cuando el equipo utilice el flujo con `uv`.
- No versiones `.venv/`, logs ni datos procesados locales.
- Configura los secretos fuera del repositorio tomando `.env.example` como
  referencia.
- `main.py` se mantiene como lanzador compatible. Con `pip` y el entorno
  activado:

  ```bash
  python main.py
  ```

  Con `uv`:

  ```bash
  uv run python main.py
  ```

`pyproject.toml` no es exclusivo de `uv`: también es entendido por `pip`, que
utiliza `setuptools` como backend de construcción. `requirements.txt` se
mantiene como alternativa para instalar dependencias directamente con `pip`.
Ambos flujos (`pip`/`venv` y `uv`) son válidos; el equipo puede elegir uno sin
necesidad de mezclar ambos en el mismo entorno.

### Despliegue de la interfaz gráfica

La interfaz gráfica se publica mediante el entry point `climegreen-gui` y se
basa en Tkinter. Tkinter no se instala desde `pyproject.toml`: debe estar
disponible en el sistema operativo.

En Debian, Ubuntu o WSL, instálalo con:

```bash
sudo apt update
sudo apt install python3-tk
```

En Windows, Tkinter normalmente se incluye al instalar Python desde
[python.org](https://www.python.org/downloads/). Si no está disponible,
reinstala Python habilitando el componente Tcl/Tk.

Con `uv`, sincroniza el entorno y ejecuta la GUI:

```bash
uv sync
uv run climegreen-gui
```

Con `pip` y `.venv`, instala el paquete y ejecuta el entry point:

```bash
# Con el entorno .venv activado
python -m pip install .
climegreen-gui
```

Durante el desarrollo puede instalarse en modo editable:

```bash
python -m pip install -e ".[dev]"
climegreen-gui
```

Si la aplicación se cierra inmediatamente o aparece un error relacionado con
`tkinter`, comprueba la instalación de Tkinter antes de revisar el código de
CLIMEGREEN.

### Publicar la interfaz web en Render

El archivo `render.yaml` configura la aplicación Flask para ejecutarse con
Gunicorn en Render. Para publicarla sin ejecutar comandos en tu ordenador:

1. Sube el repositorio a GitHub.
2. En Render, crea un **Blueprint** y conecta el repositorio y la rama que
   contiene `render.yaml`.
3. Confirma la creación del servicio web. Render instalará las dependencias y
   ejecutará la aplicación; comparte la URL pública que te asigne.

La aplicación permite que cualquier visitante envíe mediciones desde el
formulario. El plan gratuito de Render usa almacenamiento efímero: los cambios
en el archivo JSON pueden perderse al reiniciar o volver a desplegar el
servicio. No lo uses para datos que deban conservarse.

---

## Uso de la aplicación

Las tres interfaces se ejecutan desde la raíz del proyecto. Con `uv` se
antepone `uv run`; con `pip` se ejecutan tras activar `.venv`:

| Interfaz | Comando | Descripción |
|---|---|---|
| Consola | `climegreen` (o `python main.py`) | Menú de terminal para registrar y consultar mediciones. |
| Escritorio | `climegreen-gui` | Ventana Tkinter con pestañas de mediciones y estadísticas. |
| Web | `climegreen-web` | Servidor Flask en `http://localhost:5000`. |

Antes del primer uso, genera el histórico inicial si aún no existe (ver
«Preparar el dataset inicial» más abajo).

### Consola: opciones del menú principal

| Opción | Descripción |
|:------:|---|
| **1** — Registrar medición | Solicita fecha (`DD/MM/AAAA`), zona (selector numerado), temperatura (°C), humedad (%), viento (km/h) y lluvia (mm). Cada dato se valida al introducirlo: si es inválido, el error indica el campo y el formato o rango admitido, y se vuelve a pedir solo ese campo. Los decimales admiten coma o punto. Si la fecha y zona ya existen, o si falla la escritura, se informa de que no se ha guardado; el aviso de éxito solo aparece tras persistir. Al guardar, muestra las alertas activadas y ofrece **1) Registrar otra medición** o **2) Volver al menú principal**. |
| **2** — Consultar por zona | Lista las mediciones de una zona (Centro, Norte, Sur, Este u Oeste), o todo el histórico si se deja vacío, con su estado de alerta. |
| **3** — Ingesta automática | Recorre las zonas configuradas, pide los datos a OpenWeather, los normaliza y guarda sin duplicar, muestra las alertas y termina con un resumen de guardados, duplicados y errores. Si una zona falla, continúa con las demás. |
| **4** — Salir | Cierra la aplicación. También se sale con `Ctrl+C`. |

### Interfaz gráfica (Tkinter)

- Pestaña **Mediciones**: formulario de alta con validación y aviso emergente
  de alertas, tabla del histórico ordenada por fecha descendente, filtros por
  zona, fecha y «solo alertas», filas coloreadas por severidad, detalle del
  registro seleccionado e **importación de mediciones desde CSV**.
- Pestaña **Estadísticas**: medias por período (diario, semanal, mensual o
  anual) y zona, con **exportación a CSV**.

### Interfaz web (Flask)

- `/` — formulario de nueva medición y tabla paginada (12 por página) con
  filtros por zona, fecha y «solo alertas».
- `/estadisticas` — medias por período y zona, paginadas.
- `/export/mediciones` y `/export/estadisticas` — descarga en CSV
  (con BOM UTF-8 para Excel), respetando los filtros de zona y período.

---

## Ejemplo de flujo en consola

```text
=== CLIMEGREEN ===
1) Registrar medición
2) Consultar por zona
3) Ingesta automática
4) Salir
Selecciona una opción (1-4): 1

--- Nuevo registro de medición ---
Fecha (DD/MM/YYYY): 25/11/2026

Zonas disponibles:
1) Centro
2) Norte
3) Sur
4) Este
5) Oeste
Selecciona una zona (1-5): 1
Temperatura (°C): 41,2
Humedad (%): 115
Error: Humedad no válida. Introduce un número entre 0 y 100 %.
Humedad (%): 35
Viento (km/h): 18
Lluvia (mm): 0

Registro guardado correctamente.
Protocolos activados en Centro:
  - ALERTA ROJA POR CALOR EXTREMO (41.2 °C >= 40 °C)

----------------------------------
¿Qué deseas hacer a continuación?
1) Registrar otra medición
2) Volver al menú principal
Selecciona una opción (1-2): 2
```

---

## Reglas de validación y umbrales de alerta

### Rangos válidos de entrada

| Campo | Formato / Rango |
|---|---|
| Fecha | `DD/MM/AAAA`, fecha válida de calendario y no futura |
| Zona | Centro, Norte, Sur, Este u Oeste |
| Temperatura | −20.0 a 50.0 °C |
| Humedad | 0.0 a 100.0 % |
| Viento | 0.0 a 150.0 km/h |
| Lluvia | ≥ 0.0 mm (sin máximo) |

### Umbrales de activación de alertas

Se muestra solo la alerta más alta alcanzada por cada variable:

| Fenómeno | Alerta amarilla | Alerta naranja | Alerta roja |
|---|:---:|:---:|:---:|
| Calor | ≥ 35.0 °C | — | ≥ 40.0 °C |
| Viento | — | ≥ 50.0 km/h | ≥ 70.0 km/h |
| Lluvia | ≥ 15.0 mm | — | ≥ 40.0 mm |

---

## Exploración de la API de AEMET

`notebooks/pruebas_aemet.ipynb` explora la API de AEMET OpenData con Pandas:
primera petición, descarga de estaciones, filtrado por provincia (incluida
Madrid), análisis exploratorio (nulos, duplicados, estaciones por provincia)
y visualización. Es trabajo exploratorio: la aplicación aún no consume datos
de AEMET.

Para ejecutarlo necesitas una clave gratuita de AEMET OpenData. Guárdala en
tu `.env` local como `AEMET_API_KEY` (ver `.env.example`) y nunca la subas al
repositorio. El cuaderno requiere además `pandas`, `matplotlib` y Jupyter,
que no forman parte de las dependencias de la aplicación.

---

## Pruebas unitarias

La batería actual suma **66 tests** (`test_alerts.py`, `test_cli.py`,
`test_storage.py` y `test_validations.py`). Para ejecutarla:

```bash
uv run pytest -q        # con uv
python -m pytest -q     # con pip y .venv activado
```

---

## Equipo y reparto de módulos

| Persona | Módulo | Responsabilidad |
|:---:|---|---|
| 1 | `src/climegreen/validations.py` | Validación de fechas, zonas y rangos numéricos |
| 2 | `src/climegreen/storage.py` + `data/` | Persistencia JSON, filtros y control de duplicados |
| 3 | `src/climegreen/alerts.py` + `src/climegreen/stats.py` | Umbrales de alerta y estadísticas por período |
| 4 | `src/climegreen/cli.py`, `gui.py`, `web.py` + `tests/` | Interfaces (consola, escritorio y web), integración y pruebas |

---

## Dataset meteorológico y almacenamiento

### Características del dataset

El proyecto incorpora un dataset meteorológico de prueba
correspondiente a Madrid durante el año 2025.

- Archivo CSV: `data/raw/datos_meteorologicos_prueba.csv`.
- Archivo JSON: `data/processed/datos.json`.
- Periodo: del 01/01/2025 al 31/12/2025.
- Total de registros: 1.825.
- Frecuencia: diaria.
- Registros por zona: 365.
- Zonas válidas: Centro, Norte, Sur, Este y Oeste.

Los datos por zona son simulados a partir del dataset inicial
de Madrid con fines educativos. No representan mediciones
meteorológicas oficiales de cada zona.

### Estructura de los registros

| Campo | Descripción | Unidad |
|---|---|---|
| `date` | Fecha de la medición. Formato único acordado al guardar: `AAAA-MM-DD` (ver «Esquema de datos e interfaces») | Fecha |
| `zone` | Zona geográfica | Texto |
| `temperature` | Temperatura media diaria | °C |
| `humidity` | Humedad relativa | % |
| `wind` | Velocidad del viento | km/h |
| `rain` | Precipitación diaria | mm |

### Conversión del dataset

El script `scripts/convert_dataset.py` transforma el archivo CSV al formato
JSON utilizado por la aplicación.

Para generar el JSON inicial:

```bash
python scripts/convert_dataset.py
```

> **Atención:** al ejecutarlo como script, el conversor regenera
> `data/processed/datos.json` desde el CSV y **sustituye el histórico
> existente**, incluidas las mediciones añadidas desde las interfaces.
> Ejecútalo solo para preparar el dataset inicial o para restablecerlo.

### Módulo de almacenamiento

El módulo `storage.py` proporciona las siguientes funciones:

| Función | Responsabilidad |
|---|---|
| `load_data()` | Lectura del JSON y gestión de errores. |
| `save_data()` | Escritura segura y copia de seguridad. |
| `add_record()` | Incorporación de registros y rechazo de duplicados. |
| `filter_by_zone()` | Consulta de registros por zona geográfica. |

Cada registro se identifica mediante la combinación de fecha
y zona, permitiendo almacenar mediciones de distintas zonas
en un mismo día.

### Pruebas del módulo de almacenamiento

El archivo `tests/test_storage.py` contiene pruebas unitarias que verifican la
lectura, escritura, persistencia, gestión de errores, copias de seguridad,
prevención de duplicados y filtrado por zonas.

Para ejecutar las pruebas:

```bash
uv run pytest tests/test_storage.py -v
```

Las pruebas utilizan archivos temporales para evitar
modificar el histórico meteorológico.

### Preparar el dataset inicial (`datos.json`)

Antes de ejecutar la aplicación con los datos de prueba, ejecuta:

```bash
python scripts/convert_dataset.py
```
