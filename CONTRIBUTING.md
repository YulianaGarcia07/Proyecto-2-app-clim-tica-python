# Guía de contribución — CLIMEGREEN

Este documento define cómo trabajamos en el proyecto: ciclo de cambios, estilo de commits, revisión de código y criterios de aceptación. Aplica a todo el equipo; la última sección indica cómo proponer cambios desde fuera.

> **Flujo de ramas (GitFlow):** `main` es la rama estable y `develop` la de
> integración. Todo trabajo se hace en ramas cortas desde `develop`
> (`feature/<n>-<tema>`, `docs/<n>-<tema>`, `fix/<n>-<tema>`, donde `<n>` es el
> número de issue) y vuelve a `develop` mediante Pull Request. A `main` solo
> llegan merges desde `develop` (releases) o `hotfix/<tema>` urgentes.

---

## Ciclo de trabajo

- **Nunca se hace push directo a `main` ni a `develop`.** Todo cambio llega mediante Pull Request a `develop`.
- Antes de empezar: actualiza tu copia local de `develop` y crea tu rama desde ahí, con el nombre sugerido en el issue (p. ej. `docs/5-esquema-interfaces`).
- Haz commits pequeños y frecuentes; cada uno debe compilar y no romper los tests existentes.
- Trabaja en tu módulo asignado. Si necesitas tocar el módulo de otra persona, coordínalo antes (o propón un par de líneas y avísale en el PR).
- Antes de terminar la sesión: trae los cambios que hayan subido los demás y resuelve conflictos en tu rama.

### Al terminar: Pull Request

1. Sube tu rama y abre un PR hacia `develop` con título claro, descripción de qué hace y por qué, y enlace al issue que cierra (p. ej. «Closes #5»).
2. **Revisión en pareja**: otra persona del equipo revisa el código antes de aprobar. La persona que abre el PR no puede aprobarse a sí misma.
3. Merge solo cuando el PR esté aprobado.

### Rotación

El rol de *git master* (quien revisa y aprueba PRs de mayor impacto, y mantiene `develop` y `main` limpias) rota por sprint y se asigna en la tarea de roles del sprint en GitHub Projects.

---

## Estilo de commits

Seguimos **Conventional Commits** (ya se usa así en el repo):

| Tipo | Cuándo se usa | Ejemplo |
|---|---|---|
| `feat:` | nueva funcionalidad | `feat(alerts): add heat alert thresholds` |
| `fix:` | corrección de un bug | `fix(storage): reject duplicate records` |
| `docs:` | solo documentación | `docs(readme): update menu options` |
| `test:` | pruebas | `test(validations): reject invalid humidity` |
| `refactor:` | cambiar código sin cambiar comportamiento | `refactor(main): extract number input helper` |
| `chore:` | tareas de mantenimiento | `chore(repo): ampliar .gitignore` |

Reglas: mensaje en minúsculas, imperativo ("implementar", no "implementé"), con ámbito `(modulo)` cuando aplique.

---

## Estilo de código

- **Python 3.10+** con type hints en las firmas públicas.
- Código, nombres de módulos, funciones y variables en inglés usando `snake_case` (`validate_date`, `add_record`); no se utiliza camelCase.
- Cada función pública lleva docstring de una línea explicando qué hace, no cómo.
- Los errores se comunican al usuario por consola con mensajes claros; nunca se propagan excepciones sin gestionar hacia el menú principal.

### Contratos entre módulos

El esquema de datos y las interfaces entre módulos están acordados y escritos en el README («Esquema de datos e interfaces», tarea #5). Si necesitas cambiar una firma (nombre, parámetros, retorno) o un campo del esquema, **actualiza esa sección en el mismo PR, avísalo en el daily y avisa a la persona dueña del módulo afectado**: las tres interfaces dependen de esos contratos.

---

## Definition of Done

Un cambio está terminado cuando:

- [ ] Pasa sus pruebas manuales con entradas válidas e inválidas.
- [ ] Ha sido revisado en pareja y el PR está aprobado.
- [ ] Está integrado en `develop` mediante PR revisado por otra pareja, sin romper los tests existentes.
- [ ] No incluye `.env` ni claves.
- [ ] No corrompe el histórico de datos en JSON (los registros anteriores se conservan).
- [ ] Si añade comportamiento nuevo, añade tests.

---

## ¿Quieres contribuir desde fuera?

Gracias por el interés. Para proponer cambios:

1. Abre primero un **issue** describiendo el problema o la mejora, antes de escribir código.
2. Sigue el estilo de commits de arriba y el flujo de PR que indique el equipo.
3. Ten en cuenta que este es un proyecto formativo: priorizamos claridad y aprendizaje sobre optimización.

Este proyecto no recoge datos personales; los datasets son ficticios (mock).
