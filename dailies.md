# Dailies — Proyecto II

Registro breve de las reuniones diarias del equipo.

## Cómo usar este archivo

- La daily dura **15 minutos como máximo**.
- Cada día anota una persona distinta. El papel de anotar rota.
- Cada persona responde solo tres cosas: **qué hice**, **qué haré hoy** y **qué me bloquea**.
- Si una discusión se alarga, se apunta en **Parking lot** y se habla después con las personas afectadas.
- Al terminar, hay que comprobar que el tablero dice la verdad: lo que se empieza hoy está en **En curso**, lo que espera revisión está en **En revisión (PR)** y lo terminado está en **Hecho**.
- Si algo está bloqueado, se marca la tarjeta como **Bloqueado**, se pone la etiqueta `bloqueado` y se escribe el motivo en su issue.
- Las entradas nuevas se añaden arriba, justo debajo de esta explicación, para ver primero la más reciente.

Tablero: https://github.com/users/YulianaGarcia07/projects/2

## Plantilla para copiar

```markdown
## Daily — AAAA-MM-DD

**Sprint:** Sprint 0 / Sprint 1 / Sprint 2
**Anota:** Nombre
**Tarjetas en curso hoy:** #..., #...

- **Oscar:** ayer… / hoy… / bloqueo: ninguno
- **Luisa:** ayer… / hoy… / bloqueo: ninguno
- **William:** ayer… / hoy… / bloqueo: ninguno
- **Roberto:** ayer… / hoy… / bloqueo: ninguno
- **Karen:** ayer… / hoy… / bloqueo: ninguno

**Parking lot:**
- Tema para hablar después de la daily, si lo hay.

**Acuerdos de hoy:**
- Acuerdo breve, si lo hay.
```

## Seguimiento sencillo del sprint (burndown)

El burndown es como el depósito de gasolina del sprint: muestra cuánto trabajo queda.

- Al empezar el sprint, el Scrum Master suma las horas estimadas de sus tarjetas.
- Al cerrar cada día de trabajo, resta las horas de las tarjetas que pasaron a **Hecho**.
- Si el número no baja durante dos días seguidos, se habla de bloqueos o de tareas demasiado grandes en la daily. No es un castigo; es una señal para pedir ayuda a tiempo.

### Sprint 0 — Preparación (hasta el 18 de diciembre de 2026)

Horas totales estimadas: 13 h (tarjetas #1 a #6).

| Día | Horas que quedan | Nota |
|---|---:|---|
| Inicio | 13 |  |
| 2026-12-17 |  |  |
| 2026-12-18 | 0 ideal | Cierre del Sprint 0 |

### Sprint 1 — Ingesta funcionando (hasta el 13 de enero de 2027)

Horas totales estimadas: 29 h (tarjetas #7 a #16).

| Día | Horas que quedan | Nota |
|---|---:|---|
| Inicio | 29 |  |
| 2026-12-21 |  |  |
| 2026-12-29 | 2 | Solo queda la #16: demo, release v0.1.0 y retrospectiva |
| 2027-01-04 |  | Reunión de vacaciones, 3 h |
| 2027-01-05 |  | Reunión de vacaciones, 3 h |
| 2027-01-12 |  |  |
| 2027-01-13 | 0 ideal | Demo, release v0.1.0 y retrospectiva |

### Sprint 2 — Comparativa y presentación (hasta el 20 de enero de 2027)

Horas totales estimadas: 31 h (tarjetas #17 a #26). La tarjeta #21, el scheduler, es deseable y es la primera en recortarse si falta tiempo.

| Día | Horas que quedan | Nota |
|---|---:|---|
| Inicio | 31 |  |
| 2027-01-14 |  |  |
| 2027-01-15 |  |  |
| 2027-01-18 |  |  |
| 2027-01-19 |  |  |
| 2027-01-20 | 0 ideal | Ensayo general y release v1.0.0 |

La presentación final es el **21 de enero de 2027**. Ese día no se programan funcionalidades nuevas.

---

## Registro de dailies

<!-- Añadir cada daily nueva justo debajo de esta línea, copiando la plantilla. -->

## Daily — 2026-12-29

**Sprint:** Sprint 1
**Anota:** William
**Tarjetas en curso hoy:** #9, #11, #12, #13, #14 y #15 cerradas hoy; del Sprint 1 solo queda la #16

- **Oscar:** hoy: sin actividad registrada en GitHub / bloqueo: ninguno registrado
- **Luisa:** hoy: PR #52 fusionado en `develop` con la opción de menú «Ingesta automática» (recorre las zonas de `config.json`, normaliza, guarda sin duplicados y muestra alertas) y PR #53 fusionado con las alertas sobre el dato automático, también en registros duplicados. Aprobó y fusionó los PR #48, #50, #54 y #55 / bloqueo: ninguno registrado
- **William:** hoy: PR #48 fusionado en `develop` con la normalización de la respuesta de OpenWeatherMap al esquema interno (`normalize_weather`: fecha ISO en hora local, viento de m/s a km/h, lluvia ausente como `None` y `source` `openweather`) y PR #55 fusionado con los reintentos con pausa y la caché sin conexión de la #13. Fusionó el PR #52 de Luisa / bloqueo: ninguno registrado
- **Roberto:** hoy: sin actividad registrada en GitHub / bloqueo: ninguno registrado
- **Karen:** hoy: PR #50 fusionado en `develop` con el logging de cada petición HTTP en `logs/api.log`, sin registrar nunca la clave ni la URL completa, y PR #54 fusionado con los tests con mock del cliente y la normalización sin internet. Fusionó los PR #47 y #53 / bloqueo: ninguno registrado

**Cierre del día:**
- PR #47 fusionado en `develop`: cierre de la daily del 2026-12-22.
- Issues #9, #11, #12, #13, #14 y #15 cerradas como completadas, con sus PR #48, #50, #52, #55, #53 y #54 fusionados en `develop`.
- La ingesta automática ya funciona de extremo a extremo: petición con reintentos, normalización, guardado sin duplicados, alertas y caché con el histórico si OpenWeather no responde.
- Suite completa en verde: `python -m pytest -q`: 79 passed, 6 subtests passed.
- Sin PR abiertos al cierre del día.

**Parking lot:**
- Ojo al crear PR: la base debe ser `develop`, no `main`. El PR #55 se creó por error contra `main` y se corrigió cambiando la base desde el botón Edit del propio PR, sin cerrar ni rehacer nada.

**Acuerdos de hoy:**
- Del Sprint 1 solo queda la #16: demo, release v0.1.0 y retrospectiva (Oscar + Roberto).
- Comentarios y docstrings del código en español en los módulos que se vayan tocando.

## Daily — 2026-12-22

**Sprint:** Sprint 1
**Anota:** William
**Tarjetas en curso hoy:** #29, #7, #8 y #10 cerradas hoy; siguiente del Sprint 1: #9

- **Oscar:** ayer: selección de Open-Meteo como API y límites del plan gratuito de OpenWeatherMap documentados en la issue #4, ya cerrada. Realizar terminal puro y una version visual con una libreria para verlo mejor / hoy: revisión y aprobación del PR #34 / bloqueo: ninguno registrado
- **Luisa:** ayer: opciones post-guardado `1) Registrar otra medición` y `2) Volver al menú principal`, con selección de zona por número, fusionadas en `develop` en el PR #40; también anotó la daily del 21 / hoy: aprobación y fusión del PR #41 en `develop` y cierre sin fusionar del PR #39 / bloqueo: ninguno registrado
- **William:** ayer: prueba de APIs y de Pandas, fusión de los PR #32, #38 y #40 y apertura del PR #34 de validación del registro CLI / hoy: el PR #34 se sustituyó por el PR #41, ya fusionado en `develop`: cada campo se valida al introducirlo, el error indica qué campo corregir y qué formato o rango se admite, se vuelve a pedir solo ese campo y el aviso de registro correcto aparece únicamente si la medición se ha guardado (`python -m pytest -q`: 31 passed) / bloqueo: ninguno registrado
- **Roberto:** ayer: interfaz y apertura del PR #39 (`develop` → `main`) / hoy: el PR #39 quedó cerrado sin fusionar / bloqueo: ninguno registrado
- **Karen:** ayer: administración de GitHub y del tablero, prueba de APIs, sincronización de `develop` con `main` en el PR #38 y cierre sin fusionar del PR #35 por conflicto en `dailies.md` / hoy: unión de `develop` en la rama del PR #34 y resolución del conflicto en `src/climegreen/cli.py` / bloqueo: ninguno registrado

**Cierre de la tarde:**
- **Oscar:** PR #43 fusionado en `develop`: variables de entorno documentadas, guías de contribución reforzadas y respuesta de ejemplo de OpenWeatherMap en `tests/fixtures/`.
- **Luisa:** PR #44 fusionado en `develop` con el cliente API de OpenWeatherMap (`fetch_weather`, timeout, `User-Agent` y errores HTTP controlados) y PR #45 fusionado con el guardado sin duplicados por fecha + zona + fuente (`save_record`, histórico intacto y copia `.bak`). También aprobó y fusionó el PR #46. Issues #8 y #10 cerradas como completadas.
- **William:** fusionó el PR #43 y abrió el PR #46 de configuración externa, fusionado en `develop` por Luisa: `config.json` con las cinco zonas, cargador en `config.py`, clave desde `.env` con error claro si falta y tests nuevos (`python -m pytest -q`: 41 passed). Issue #7 cerrada como completada y tarjeta en Done.
- La issue #29 del registro CLI también quedó cerrada como completada.

**Parking lot:**
- No abrir PR de `develop` a `main` sin revisar antes el conflicto de `dailies.md` que ya apareció en el PR #35; el PR #39 también quedó cerrado sin fusionar.

**Acuerdos de hoy:**
- La mejora del registro de mediciones del menú CLI queda integrada en `develop` con los PR #40 y #41.
- Tarjetas #7, #8 y #10 del Sprint 1 completadas hoy. Siguiente: #9 normalización de la respuesta de la API al esquema interno.

## Daily — 17-12-2026

**Sprint:** Sprint 0
**Anota:** Oscar
**Tarjetas en curso hoy:** 
Invitar colaboradoras y confirmar aceptación #1
Crear tablero, campos, etiquetas y milestones #3

-Ha trabajado todo el equipo en estas tarjetas durante toda la jornada.
⦁	Arranque del Proyecto II
⦁	Generamos las tarjetas del tablero en GitHub Projects con Muse
⦁	Acordamos la organización del equipo (roles, rotación de parejas y GitFlow),
⦁	Elegimos el Proyecto I base (`unternehmer-uhm/climegreen`),
⦁	clonamos el nuevo repositorio en mi equipo y probé la aplicación y los tests
⦁	Verificamos el funcionamiento de la app base / bloqueo: ninguno
⦁	Participamos en la definición del flujo de trabajo
⦁	Acordamos el reparto y reglas Scrum/GitFlow,

**Parking lot:**
- No hay

**Acuerdos de hoy:**
- Revisar las API y acordar que aplicacion que se usara para consulta externa.

## Daily — 18-12-2026

**Sprint:** Sprint 0
**Anota:** Karen
**Tarjetas en curso hoy:** #Probar AEMET y guardar respuesta de ejemplo sin clave #4
Ha trabajado todo el equipo en esta tarjeta durante toda la jornada.

Evidencias:
![alt text]({5C8F7844-1CC5-40C0-9CAE-3D04161C439F}-1.png)
![alt text]({0BFDE93F-82BC-4C1A-80D6-226B9EF06431}-1.png)

**Tarjetas done:** 
Invitar colaboradoras y confirmar aceptación #1
Crear tablero, campos, etiquetas y milestones #3





**Parking lot:**
- Tema para hablar después de la daily, si lo hay.

**Acuerdos de hoy:**
- Acuerdo breve, si lo hay

## Daily — 2026-12-21

**Sprint:** Sprint 1
**Anota:** Luisa
**Tarjetas en curso hoy:** #7, #8, #9

- **Oscar:** Seleción Openmeteo como API para trabajar datos en el proyecto.
- **Luisa:** ayer: el Postman no funcionaba para probar la API Open-Meteo / hoy: por completar / bloqueo: ninguno
- **William:** Prueba de APIS, aplicación de librería PANDAS para mejor visualización de los datos.
- **Roberto:** Interfaz
- **Karen:** Administra GitHub y actualiza dashboard. Prueba de APIs.

**Parking lot:**
- Ninguno

**Acuerdos de hoy:**
- Issue #29: repartición de las tareas del Sprint 1 correspondientes a mejorar el registro de mediciones en el menú CLI.

**Cierre del día (actualizado el 2026-12-22):**
- Issues #2 (verificar instalación, tests y app en los 5 equipos) y #4 (probar OpenWeatherMap/AEMET y guardar respuesta de ejemplo sin clave) cerradas como completadas.
- PR #32 fusionado en `develop`: dailies del Sprint 0.
- PR #37 fusionado en `main`: daily del 2026-12-21.
- PR #35 (`develop` → `main`) cerrado sin fusionar por conflicto en `dailies.md`; sustituido por el PR #38, que sincronizó `develop` con `main` tras el PR #33 conservando las dailies del 17, 18 y 21, y quedó fusionado en `develop`.
- PR #40 fusionado en `develop`: selección de zona por número y opciones post-guardado `1) Registrar otra medición` y `2) Volver al menú principal` (criterios de Luisa de la issue #29).
- PR #34 abierto: validación campo a campo del registro CLI (criterios de William de la issue #29); quedó pendiente de resolver el conflicto con `develop`.
- PR #39 abierto (`develop` → `main`, Roberto); quedó pendiente de revisión.
