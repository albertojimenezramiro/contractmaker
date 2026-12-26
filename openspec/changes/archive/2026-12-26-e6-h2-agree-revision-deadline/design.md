# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy (E4-H3) y condiciona el resto:

- `Job.revision_days()` da 0 en un encargo urgente y, si no, el doble de `turnaround_days()`. El contrato y la
  página se lo piden al encargo, así que un plazo acordado puesto en el dominio llega solo a ambos.
- `AgreedTurnaroundField` ya resuelve el patrón «Sustituir un valor calculado» (guía, §5) para el plazo de
  realización, que solo se acuerda en un encargo urgente. El de cambios es su espejo: solo en uno no urgente.
- `DaysField`, `parse_days`, `validate_agreed_days` y `MAX_AGREED_DAYS` ya existen.
- `Job.contract_obstacles()` dice lo que impide generar, y `PageFields` junta las correcciones de los campos
  con un valor no válido, que sustituyen a los impedimentos que repetirían.

## Goals / Non-Goals

**Goals:**

- Que el campo se comporte igual en los dos plazos, con una sola implementación.
- Que no salga un contrato con menos días para pedir cambios que para hacer el trabajo.

**Non-Goals:**

- Cambiar cómo se comporta el plazo de realización acordado.
- Cambiar la plantilla del contrato.

## Decisions

### 1. El encargo guarda el plazo de cambios acordado y decide cuál cuenta

- `Job` gana `agreed_revision_days: int | None` (parámetro del constructor, `None` por defecto) y
  `set_agreed_revision_days(days)`, con `None` para quitarlo.
- El método comprueba, por este orden, el bloqueo, que el encargo no sea urgente (`JobRushError`) y que los días
  estén entre 1 y 9999 (`InvalidDaysError`). No cambia nada si falla.
- `revision_days()` devuelve 0 si el encargo es urgente; si no, el acordado si lo tiene, y si no, el doble del
  de realización.
- El máximo de 9999 es el mismo del plazo de realización (RF-38). RF-20 y la historia no ponen ninguno; lo aceptó el
  usuario el 26/12/2026.

- **Alternativa:** un objeto de valor para los días (apuntada en el `design.md` de E4-H3). Sigue siendo un
  entero con un rango que ya comprueba una sola función; un tipo nuevo obligaría a cambiar el plazo de
  realización sin ganar ninguna regla.
- **Alternativa:** rechazar un plazo menor que el de realización al ponerlo. RF-20 pide aceptarlo: las horas
  pueden crecer después.

### 2. Un motivo nuevo para no generar

- `ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND`, que `contract_obstacles()` da si el encargo no es urgente,
  tiene plazo acordado y es menor que `turnaround_days()`. Va detrás de la documentación, en el orden de la
  página.
- El aviso dice «El plazo de cambios, de 4 días, es menor que el de realización, de 5.», con «1 día» en
  singular.

### 3. Una columna que admite `NULL`

La migración 9 añade `agreed_revision_days INTEGER CHECK (agreed_revision_days >= 1)` a `jobs`. `NULL` es «sin
plazo acordado», como quedan los encargos anteriores. Se guarda y se lee como `agreed_turnaround_days`.

### 4. Un solo campo para los dos plazos acordados

`AgreedTurnaroundField` pasa a ser `AgreedDaysField(term, saver)`, en `ui/agreed_days.py`. `term` es un
`AgreedDays`, una `@dataclass(frozen=True)` con lo que cambia de un plazo a otro:

| | Realización | Cambios |
|---|---|---|
| Etiqueta | «Plazo acordado (días laborables)», sin cambios | «Plazo de cambios acordado (días laborables)» |
| Se admite | en un encargo urgente | en uno no urgente |
| Lee y pone | `agreed_turnaround_days` | `agreed_revision_days` |
| Corrección | «el plazo de realización» | «el plazo de cambios», que sustituye al motivo de la decisión 2 |

`JobDeadlines` pone los dos debajo de sus filas; nunca se ven a la vez. El resto del comportamiento (guardar al
salir, oculto no tiene nada pendiente, solo lectura con «PDF generado») es el de E4-H3, decisión 3.

- **Alternativa:** un segundo componente copiado, o una subclase. Serían dos sitios que mantener iguales, y el
  proyecto prefiere componer a heredar.

Los tests de E4-H3 que comprueban que un encargo no urgente no tiene **ningún** campo en los plazos pasan a
comprobar que no tiene el del plazo de realización, que es lo que dice su scenario.

### Término

«Plazo de cambios acordado», en código `agreed_revision_days`, se añade a «Plazo de cambios» en el glosario en
E6-H2.T1. El usuario aprobó la etiqueta y el término el 26/12/2026.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

Ninguna pide un ADR: la 3 usa las migraciones de ADR-0016 y un entero opcional se deshace con otra migración; la
1 aplica ADR-0014; la 4 reutiliza un patrón ya aprobado, y en la guía solo cambia la fila del componente.

### Criterios, scenarios y tests

| Criterio | Scenario (capability) | Test | Cierra |
|---|---|---|---|
| CA-1 | «Poner un plazo de cambios acordado» (`estimates`) | interfaz; dominio | T3 |
| CA-2 | «Un plazo menor o mayor que el calculado» (`estimates`) | interfaz; dominio | T3 |
| CA-3 | «El plazo de cambios acordado no cambia al cambiar las horas» (`estimates`) | interfaz; dominio | T3 |
| CA-4 | «Al borrar el plazo de cambios acordado vuelve el calculado» (`estimates`) | interfaz; dominio | T3 |
| CA-5 | «El plazo acordado es solo de su encargo» (`estimates`) | interfaz | T3 |
| CA-6 | «En un encargo urgente no hay campo del plazo de cambios» (`estimates`) | interfaz; dominio | T3 |
| CA-7 | «Marcar urgente no borra el plazo de cambios acordado» (`estimates`) | interfaz; dominio | T3 |
| CA-8 | «Un plazo de cambios no válido no se acepta» y «…demasiado grande…» (`estimates`) | interfaz; dominio | T3 |
| CA-9 | «Con un plazo de cambios no válido en pantalla no se genera» (`contracts`) | interfaz | T4 |
| CA-10 | «Al marcar urgente, un plazo de cambios no válido deja de contar» (`contracts`) | interfaz | T4 |
| CA-11 | «El contrato dice el plazo de cambios acordado» (`contracts`) | interfaz | T3 |
| CA-12 | «Un plazo de cambios menor que el de realización» (`contracts`) | dominio; interfaz | T4 |
| CA-13 | «Las horas crecen después de acordar el plazo» (`contracts`) | dominio; interfaz | T4 |
| CA-14 | «En un encargo urgente no se comprueba» (`contracts`) | dominio; interfaz | T4 |
| CA-15 | «Con “PDF generado”, el plazo de cambios se ve, pero no se cambia» (`jobs`) | interfaz | T4 |
| CA-16 | «Otra ventana abierta tampoco puede cambiar el plazo de cambios» (`jobs`) | interfaz, con dos ventanas | T4 |
| CA-17 | «El plazo de cambios acordado se conserva aunque la herramienta se cierre de golpe» (`jobs`) | integración, con `SIGKILL`; interfaz | T3 |
| CA-18 | «Si no se puede guardar el plazo de cambios acordado, se avisa» (`jobs`) | interfaz | T3 |

## Risks / Trade-offs

- [El campo se rellena con el calculado y lo fija sin querer] → Nunca se rellena con él, y un test entra y sale
  del campo y cambia después las horas.
- [Al generalizar el campo se rompe el del plazo de realización] → La generalización es una tarea aparte, sin
  comportamiento nuevo, con los tests de E4-H3 en verde sin tocarlos.
- [El plazo se guarda al ponerlo, pero no al quitarlo] → El test del repositorio lo pone y lo quita, leyendo
  cada vez con un repositorio nuevo.
- [Un `0` en el campo ya oculto impide generar o borra el acordado] → Un campo oculto no tiene nada pendiente, y
  el test lo marca urgente sin salir antes del campo.

## Migration Plan

Al arrancar, la migración 9 se aplica en su transacción, con copia previa de la base de datos. Para volver atrás
se recupera esa copia.
