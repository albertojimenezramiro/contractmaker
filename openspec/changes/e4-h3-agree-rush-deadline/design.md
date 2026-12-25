# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- `Job.turnaround_days()` calcula el plazo de las horas; `revision_days()` parte de él y da 0 si el encargo es
  urgente. El contrato y la página piden los dos al encargo, así que un plazo acordado puesto en el dominio
  llega solo a ambos.
- Todo cambio pasa por un método que comprueba el bloqueo. Las pestañas comparten la instancia de cada encargo
  (ADR-0016).
- `JobSaver.on_save` avisa a lo que la página calcula, y `JobSaver.fields` recoge los campos que guardan al
  salir: lo pendiente se toma antes de generar, y lo no válido lo nombra el aviso.
- `JobDeadlines` solo lee: tres filas fijas.
- E4-H2 está sin fusionar. Cambia `QuoteSummary`, la plantilla y el requisito «Los plazos concuerdan con su
  número de días» de `contracts`. Este cambio no los toca: lo suyo en `contracts` va en requisitos nuevos.

## Goals / Non-Goals

**Goals:**

- Que el plazo calculado y el acordado no se puedan confundir, ni quedar fijo un plazo que nadie ha decidido.
- Que un valor escrito en un campo oculto no impida nada ni llegue al encargo.

**Non-Goals:**

- El plazo de cambios a mano (RF-20, E6).
- La cláusula «Urgencias» y el recargo en el contrato (E4-H2).
- Que una ventana se ponga al día sin que el diseñador haga nada en ella.

## Decisions

### 1. El encargo guarda el plazo acordado y decide cuál cuenta

- `Job` gana `agreed_turnaround_days: int | None` (parámetro del constructor, `None` por defecto) y
  `set_agreed_turnaround_days(days)`, con `None` para quitarlo.
- El método comprueba, por este orden, el bloqueo, que el encargo sea urgente (`JobNotRushError`) y que los
  días estén entre 1 y 9999 (`InvalidDaysError`). No cambia nada si falla.
- `turnaround_days()` devuelve el acordado si el encargo es urgente y lo tiene, y si no, el de las horas.
  `revision_days()` no cambia: en un urgente da 0, y en los demás parte del calculado.
- El máximo de 9999, decidido por el usuario el 25/12/2026: RF-38 no pone ninguno, pero un número enorme no
  cabe en la base de datos.

- **Alternativa:** un objeto de valor para los días. Es un entero con un rango que solo se usa aquí; si E6
  necesita el mismo para el plazo de cambios, se extrae entonces.
- **Alternativa:** borrar el acordado al desmarcar la urgencia. RF-38 pide conservarlo.

### 2. Una columna que admite `NULL`

La migración 8 añade `agreed_turnaround_days INTEGER CHECK (agreed_turnaround_days >= 1)` a `jobs`. `NULL` es
«sin plazo acordado», como quedan los encargos anteriores. Entra en `_COLUMNS`, el `INSERT` y el `UPDATE` del
repositorio SQLite, y el repositorio en memoria lo copia.

### 3. `DaysField` y `AgreedTurnaroundField`

- `parse_days(text) -> int | None`, en `domain/formats.py`: vacío es `None`; si no es un entero de 1 a 9999,
  `InvalidDaysError` con el mensaje en castellano: «Escribe un número entero de días, 1 o más» o, por encima
  del máximo, «Escribe como mucho 9999 días».
- `DaysField`, pieza base nueva en `ui/base.py`, aprobada por el usuario el 25/12/2026: un campo con teclado
  numérico y su error debajo. Estados: «vacío», «con días», «no válido», «solo lectura».
- `AgreedTurnaroundField(job, saver)`, en `ui/agreed_turnaround.py`, con la etiqueta «Plazo acordado (días
  laborables)». `JobDeadlines` recibe el `saver` y lo pone debajo de sus filas, que siguen siendo de lectura.

Como en las horas, recuerda el último texto que tomó del encargo o le dio:

| Situación | Qué hace |
|---|---|
| Se sale del campo sin cambiarlo | Nada; reintenta un guardado fallido |
| Se sale con un valor válido | Lo da al encargo, guarda y normaliza el texto |
| Se sale con un valor no válido | Muestra el error; el encargo no cambia |
| Se sale y el encargo ya no es urgente (otra ventana) | No da nada al encargo; se pone al día |
| La página guarda y el encargo es urgente | Muestra el del encargo, salvo que haya algo escrito sin tomar |
| La página guarda y el encargo no es urgente | Se oculta, recupera el texto del encargo y quita el error |

Oculto no tiene nada pendiente para `PageFields`: por eso un `0` sin corregir deja de contar al desmarcar.
Para el aviso de generar, da `Correction("el plazo de realización", (), (2,))`, detrás de la fecha de comienzo
y de las horas.

- **Alternativa:** el campo en la propia fila «Plazo de realización», o botones «Poner plazo a mano» y «Volver
  al calculado». El usuario eligió el campo aparte el 25/12/2026.

**Texto para la guía** (§5, «Formularios»), con el patrón aprobado por el usuario el 25/12/2026; se escribe en
E4-H3.T3:

> - **Sustituir un valor calculado.** La fila del valor calculado sigue mostrando, solo para leer, el que
>   cuenta. Debajo, un campo aparte para el valor a mano: vacío significa el calculado, nunca se rellena con
>   él, y borrarlo vuelve al calculado. Se guarda al salir. Cuando no se admite un valor a mano, como en un
>   encargo que no es urgente, el campo se oculta, y lo escrito en él deja de contar.

### Término

«Plazo acordado», en código `agreed_turnaround_days`, aprobado por el usuario el 25/12/2026. Se añade a «Plazo
de realización» en el glosario, en E4-H3.T1.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- **La 2 no pide un ADR.** ADR-0016 decide que el esquema cambia con migraciones numeradas y copia previa. Un
  entero opcional se deshace con otra migración, perdiendo solo ese dato.
- La 1 aplica ADR-0014: lo que se guarda es lo que el diseñador decide, no lo que se calcula.
- La 3 fija un patrón de interfaz y una pieza base: van a la guía, no a un ADR, con la aprobación del usuario.

### Criterios, scenarios y tests

| Criterio | Scenario (capability) | Test | Cierra |
|---|---|---|---|
| CA-1 | «Poner un plazo acordado» (`estimates`); «El acordado sustituye al calculado» (`calculations`) | interfaz; dominio | T3 |
| CA-2 | «Un plazo menor o mayor que el calculado» (`estimates`) | interfaz; dominio | T3 |
| CA-3 | «Un plazo no válido no se acepta» y «…demasiado grande…» (`estimates`) | interfaz; dominio | T3 |
| CA-4 | «El plazo acordado no cambia al cambiar las horas» (`estimates`) | interfaz; dominio | T3 |
| CA-5 | «Al borrar el plazo acordado vuelve el calculado» y «Entrar y salir…» (`estimates`) | interfaz; dominio | T3 |
| CA-6 | «En un encargo no urgente no hay campo» (`estimates`) | interfaz; dominio | T3 |
| CA-7 | «Desmarcar la urgencia no borra el plazo acordado» (`estimates`) | interfaz; dominio | T3 |
| CA-8 | «Un plazo acordado de varios días», «…de un día» y «Lo escrito y sin salir…» (`contracts`) | interfaz | T3 |
| CA-9 | «Con un plazo no válido en pantalla no se genera» (`contracts`) | interfaz | T4 |
| CA-10 | «Al desmarcar urgente, un plazo no válido deja de contar» (`contracts`) | interfaz | T4 |
| CA-11 | «El plazo acordado se conserva aunque la herramienta se cierre de golpe» (`jobs`) | integración, con `SIGKILL`; interfaz | T3 |
| CA-12 | «Si no se puede guardar el plazo acordado, se avisa» (`jobs`) | interfaz | T3 |
| CA-13 | «Un cambio de proyecto en una ventana atrasada…» (`jobs`) | interfaz, con dos ventanas | T4 |
| CA-14 | «Con “PDF generado”, el plazo se ve, pero no se cambia» (`jobs`) | interfaz | T4 |
| CA-15 | «Otra ventana abierta tampoco puede cambiar el plazo» (`jobs`) | interfaz, con dos ventanas | T4 |

## Risks / Trade-offs

- [El campo se rellena con el calculado y lo fija sin querer] → Nunca se rellena con él, y un test entra y sale
  del campo y cambia después las horas.
- [Un encargo desmarcado usa el plazo acordado] → Test del dominio con los 5 y 10 días de CA-7.
- [El plazo se guarda al ponerlo, pero no al quitarlo] → El test del repositorio lo pone, lo quita y desmarca,
  leyendo cada vez con un repositorio nuevo.
- [`blur` del campo y clic en «Urgente» o «Generar contrato» llegan en otro orden] → Lo pendiente se toma antes
  de generar, y un campo oculto no tiene nada pendiente.
- [Hasta E4-H3.T4, el campo de un encargo con PDF generado se puede escribir] → El dominio lo rechaza y la
  página se vuelve a pintar; la historia no se fusiona sin T4.

## Migration Plan

Al arrancar, la migración 8 se aplica en su transacción, con copia previa de la base de datos. Para volver atrás
se recupera esa copia.
