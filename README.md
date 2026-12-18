# CLIMEGREEN — Sistema de Monitorización Climática Urbana

![Estado](https://img.shields.io/badge/estado-MVP-yellow) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Tests](https://img.shields.io/badge/tests-pytest-green)

Aplicación de terminal (MVP) desarrollada para el **Departamento de Resiliencia Urbana y Smart City** del Ayuntamiento. Permite a los técnicos de distrito digitalizar las mediciones meteorológicas manuales de parques históricos y huertos urbanos, validar la calidad de los datos, almacenarlos de forma persistente en JSON sin pérdida de información y activar alertas tempranas para los departamentos de Obras y Movilidad.

---

## Características principales

| # | Característica | Descripción |
|:-:|---|---|
| 1 | **Registro guiado y validado** | Captura de fecha (`AAAA-MM-DD`), zona geográfica, temperatura (°C), humedad (%), viento (km/h) y lluvia (mm) con control de tipos, rangos lógicos y reintentos automáticos ante entradas erróneas. |
| 2 | **Prevención de duplicados** | Detecta si ya existe una medición para la misma fecha y zona, solicitando confirmación explícita antes de sobrescribir. |
| 3 | **Persistencia segura en JSON** | Lee el histórico procesado (`data/processed/datos.json`, generado desde `data/raw/datos_meteorologicos_prueba.csv`) y añade nuevos registros sin borrar los anteriores. |
| 4 | **Alertas tempranas** | Evalúa automáticamente umbrales de riesgo (amarillo y rojo) por calor, viento y lluvia. |
| 5 | **Consulta y estadísticas por zona** | Filtra registros por distrito o zona y calcula métricas básicas (temperatura media/máxima, humedad media, viento máximo y lluvia acumulada). |
| 6 | **Trazabilidad mediante logs** | Registra las operaciones y alertas activadas en `logs/climegreen.log`. |
| 7 | **Pruebas unitarias** | Batería de tests automáticos con pytest para verificar validaciones, alertas y persistencia. |

---

## Estructura del proyecto

```text
climegreenV2/
├── data/
│   ├── raw/                   # Dataset original (CSV)
│   └── processed/             # JSON generado (no versionado)
├── logs/
│   └── climegreen.log         # Registro de eventos (generado al ejecutar)
├── scripts/
│   └── convert_dataset.py     # CSV to JSON conversion
├── src/
│   └── climegreen/            # Paquete principal (src-layout)
│       ├── __init__.py
│       ├── alerts.py          # Weather alert logic
│       ├── storage.py         # JSON persistence, filtering, and duplicates
│       ├── config.py          # Paths and valid zones
│       ├── gui.py             # Tkinter graphical interface
│       ├── cli.py             # Command-line interface
│       └── validations.py     # Date, text, and numeric validation
├── tests/                     # Pruebas unitarias con pytest
│   ├── test_alerts.py
│   ├── test_storage.py
│   └── test_validations.py
├── main.py                    # Lanzador compatible de la consola
├── pyproject.toml             # Configuración del paquete y de pytest
├── .gitignore                 # Exclusiones de Git (venv, cache, logs)
├── requirements.txt           # Dependencias externas del proyecto
└── README.md                  # Documentación del proyecto