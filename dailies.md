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
