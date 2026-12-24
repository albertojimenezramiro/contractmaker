# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- `calculation.py` es el único sitio que redondea (ADR-0012). `RUSH_SURCHARGE_RATE` ya está en él, sin usar;
  `vat(base)` ya recibe una base, no un subtotal.
- `Job` calcula cada importe y cada plazo cuando se le piden, y no los guarda (ADR-0014). Todo cambio pasa por
  un método que comprueba el bloqueo.
- `Job.set_hours` rechaza unas horas con las que los importes del encargo no se pueden calcular: un encargo
  siempre tiene precio, y la lista, que pide el total de todos, siempre se abre.
- Las pestañas comparten la instancia de cada encargo (ADR-0016). `JobSaver.on_save` avisa a lo que la página
  calcula después de cada guardado y al salir de un campo sin cambiarlo; `unless_locked()` vuelve a pintar la
  página si el encargo se ha bloqueado en otra.
- `JobAmounts.refresh()` y `JobDeadlines.refresh()` solo cambian el texto de unas filas fijas.
- E5-H1, sin fusionar, cambia `job_page.py`, `open_jobs.py`, la guía de interfaz y el catálogo de estados, y
  modifica en la spec `jobs` «Página de un encargo con “PDF generado”» y «Otra ventana no cambia un encargo con
  “PDF generado”». Este cambio no los toca: lo suyo va en requisitos nuevos, para que ningún archivado pise al
  otro.

## Goals / Non-Goals

**Goals:**

- Que marcar o desmarcar la urgencia no pueda fallar por los importes.
- Que la línea del recargo aparezca y desaparezca sin repintar nada, para que el teclado no pierda su sitio.

**Non-Goals:**

- La línea del recargo y la cláusula «Urgencias» en el contrato (E4-H2). `QuoteSummary` no cambia aquí.
- El plazo de realización acordado (E4-H3) y el plazo de cambios manual (E6).
- Que una ventana se ponga al día sin que el diseñador haga nada en ella.

## Decisions

### 1. El encargo sabe si es urgente, y sin urgencia no hay recargo

- `calculation.py` gana `rush_surcharge(subtotal)`, el 50 % redondeado, con la misma función que el IVA y el
  anticipo.
- `Job` gana la propiedad `is_rush` (parámetro del constructor, `False` por defecto), `set_rush(is_rush)`, que
  comprueba el bloqueo, y `rush_surcharge()`, que da `None` si el encargo no es urgente.
- `vat()` y `total()` parten del subtotal más el recargo, si lo hay. `deposit()` y `final_payment()` no cambian,
  porque parten del total. `revision_days()` da 0 si es urgente; las reglas de los plazos no cambian.

`None` y no 0,00 €: un encargo urgente sin horas tiene un recargo de 0,00 € que se tiene que ver (CA-6), y uno
que no es urgente no tiene ninguno. Así nadie puede decidir si pinta la línea mirando el importe, ni aquí ni en
el contrato de E4-H2.

- **Alternativa:** dos métodos, marcar y desmarcar. La casilla da un valor, y volver a poner el que ya tiene
  (la otra ventana lo marcó antes) no es un error.

### 2. Unas horas se aceptan solo si el encargo cabe con urgencia y sin ella

El recargo sube los importes, así que un encargo que hoy cabe podría dejar de caber al marcarlo. `set_hours`
pasa a comprobar los importes de las dos formas, sea o no urgente el encargo en ese momento. No basta con
comprobar la urgente, que es la mayor: el cálculo exige ser exacto, y hay importes de 27 cifras que con el
recargo salen exactos y sin él no (comprobado con `calculation.py`). Para no cambiar el encargo mientras se
comprueba, el total se calcula en una función privada que recibe el subtotal y si es urgente, y que usan también
`vat()` y `total()`.

Solo cambia para importes del orden de 10^25 €: por ejemplo, 10^25 horas a 7 €/h se aceptaban y ahora no. Hay
que bajar esas cifras en los tests de `test_job.py` y `test_job_page.py` que las dan por buenas; con un 78
seguido de 23 ceros a 7 €/h, cada entregable cabe y el subtotal de dos no, que es lo que probaban.

- **Alternativa:** que `set_rush` rechace la marca, como `set_hours` rechaza las horas. La casilla necesitaría un
  error propio, con su texto, su estado y su criterio, para un caso que no se va a dar.
- **Alternativa:** no hacer nada. Un encargo marcado así dejaría sin abrir la lista entera.

### 3. La marca es una columna `is_rush` en `jobs`

La migración 7 añade `is_rush INTEGER NOT NULL DEFAULT 0 CHECK (is_rush IN (0, 1))`: los encargos anteriores
quedan como no urgentes. `sqlite3` escribe `True` como 1, y al leer se convierte con `bool()`. La columna entra
en `_COLUMNS`, en el `INSERT` y en el `UPDATE` de `_UPSERT`; `InMemoryJobRepository` la copia también.

- **Alternativa:** un texto, como las fechas y las cantidades. Aquellas lo son por exactitud y por orden; un sí
  o no no lo necesita, y 0 y 1 es lo que hacen SQLite y `sqlite3`.

### 4. `RushMark`: una casilla justo encima de los importes

`ui/rush_mark.py`, con `RushMark(job, saver)`, una casilla con la etiqueta «Urgente».

- **Al pulsarla:** dentro de `saver.unless_locked()`, `job.set_rush(valor)` y `saver.save()`. Si el encargo se ha
  bloqueado en otra ventana, la página se vuelve a pintar tal como está, con la casilla como la tiene el encargo.
- **`refresh()`**, apuntado en `saver.on_save`, le da el valor del encargo. Dar valor a una casilla llama a su
  manejador como si la pulsara el diseñador, así que mientras tanto no hace caso, como en `RequiredDocumentList`.
- **Con «PDF generado»:** `READ_ONLY_CLASS` y `tabindex` -1, como las casillas de la documentación (guía, §5).

**Dónde va:** entre la documentación y «Importes del encargo», para que el diseñador vea al lado lo que cambia al
pulsarla. En una página con varios entregables, los datos del principio no están a la vista a la vez que los
importes.

- **Alternativa:** junto a la fecha de comienzo, en `JobDataForm`. Es un dato del encargo, pero su efecto
  quedaría fuera de la pantalla.
- **Alternativa:** dentro de `JobAmounts`. Ese bloque solo se lee (RF-35), y la marca también cambia los plazos.

**Texto para la guía** (§5, «Formularios»), aprobado por el usuario el 24/12/2026; se escribe en E4-H1.T3:

> - **Marcar un sí o no.** Un dato del encargo que es sí o no, como la urgencia, es una sola casilla con el
>   término del glosario como etiqueta. Se guarda al momento, sin botón, y se pone al día con lo que se cambie en
>   otra ventana cuando la página guarda. «Urgente» va justo encima de los importes del encargo, para que se vea
>   al lado lo que cambia.
> - Una línea que solo existe a veces, como el recargo por urgencia, se pinta siempre y se oculta, sin repintar
>   el bloque. Lo que decide es el dato, no el importe: un recargo de 0,00 € se ve.

### 5. La línea del recargo se pinta siempre y se oculta

`JobAmounts` pinta siempre la fila «Recargo por urgencia (50 %)», entre el subtotal y el IVA, y `refresh()` hace
visibles o no su etiqueta y su importe según `rush_surcharge()` sea `None`. Es la misma etiqueta que E4-H2 pide en
el contrato. Ocultas, las dos celdas no ocupan sitio en la rejilla. `JobDeadlines` no cambia: ya pide
`revision_days()` al encargo.

- **Alternativa:** volver a pintar el bloque. Los importes no tienen foco, pero la guía ya dice que se cambia solo
  el texto, y crear y borrar filas descuadraría su orden.

### 6. Catálogo de estados

- `RushMark`: «sin marcar», «marcado», «solo lectura».
- `JobAmounts`: se añaden «urgente» y «urgente sin horas».

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

- **Guardar la marca (3) no pide un ADR.** Es un formato de datos guardados, así que se ha mirado aparte.
  ADR-0016 ya decide que la urgencia se guarda en la cabecera del encargo y que el esquema cambia con
  migraciones numeradas y copia previa. Lo único nuevo es escribir un sí o no como 0 o 1: se deshace con otra
  migración sin perder nada, no contradice ADR-0012 ni ADR-0019 (cantidades y fechas), y ninguna historia
  pendiente guarda otro sí o no (E4-H3 y E6 guardan días).
- La 1 aplica ADR-0012 y ADR-0014. La 2 amplía una regla del dominio sin tocar lo guardado, y se deshace en un
  método.
- **La 4 y la 5 sí fijan un patrón de interfaz:** va a la guía, no a un ADR, ya con la aprobación del usuario
  (condición propia de E4-H1.T3).

### Criterios, scenarios y tests

| Criterio | Scenario (capability) | Test | Cierra |
|---|---|---|---|
| CA-1 | «Al marcar la urgencia, el precio lleva el recargo» (`estimates`); «Recargo del contrato 20240024» (`calculations`) | interfaz; dominio | T3 |
| CA-2 | «Al marcar la urgencia, el plazo de cambios pasa a cero» (`estimates`); «Plazo de cambios de un encargo urgente» (`calculations`) | interfaz; dominio | T3 |
| CA-3 | «Al desmarcar la urgencia, vuelve el precio de antes» y «…vuelve el plazo de cambios» (`estimates`); «Un encargo que no es urgente no tiene recargo» (`calculations`) | interfaz; dominio | T3 |
| CA-4 | «El recargo se redondea con el medio céntimo hacia arriba» (`estimates`); «Recargo con el medio céntimo» (`calculations`) | interfaz; dominio | T3 |
| CA-5 | «En un encargo urgente, cambiar unas horas recalcula también el recargo» (`estimates`) | interfaz; dominio | T3 |
| CA-6 | «Un encargo urgente sin horas muestra el recargo a cero» (`estimates`); «Recargo de un encargo urgente sin horas» (`calculations`) | interfaz; dominio | T3 |
| CA-7 | «La lista muestra el total de un encargo urgente» (`jobs`) | interfaz | T3 |
| CA-8 | «El recargo solo se lee» (`estimates`) | interfaz | T3 |
| CA-9 | «La urgencia se aplica en 1 segundo o menos en un encargo grande» (`estimates`) | interfaz, que se pone al día; el tiempo, a mano, en `docs/prd/mediciones-rnf.md` | T3 |
| CA-10 | «Un encargo recién creado no es urgente» y «Un encargo anterior a la urgencia no es urgente» (`jobs`); «Base de datos anterior a la urgencia» (`job-storage`) | interfaz; integración | T3 |
| CA-11 | «La marca se conserva aunque la herramienta se cierre de golpe» (`jobs`); «Cierre forzado después de marcar la urgencia» (`job-storage`) | integración, con `SIGKILL`; interfaz, al volver a abrir | T3 |
| CA-12 | «Si no se puede guardar la urgencia, se avisa» (`jobs`) | interfaz | T3 |
| CA-13 | «Un cambio de horas en una ventana atrasada conserva la marca» (`jobs`) | interfaz, con dos ventanas | T4 |
| CA-14 | «Con “PDF generado”, la marca se ve, pero no se cambia» (`jobs`) | interfaz; navegador | T4 |
| CA-15 | «Otra ventana abierta tampoco puede cambiar la marca» (`jobs`) | interfaz, con dos ventanas | T4 |
| CA-16 | «De vuelta en preparación, la marca se conserva y se puede cambiar» (`jobs`) | interfaz | T4 |

## Risks / Trade-offs

- [El IVA calculado sin el recargo no da ningún error, solo otro importe] → Las cifras de CA-1, CA-4 y CA-5, en
  los tests del dominio.
- [Si la marca falta en el `UPDATE`, se pierde al reiniciar sin ningún aviso] → El test marca y desmarca un encargo
  ya guardado y lo lee con un repositorio nuevo, al abrirlo y en la lista.
- [Un encargo guardado antes con horas del orden de 10^25 podría dejar de tener precio al marcarlo, porque la
  decisión 2 solo mira las horas nuevas] → Aceptado: ningún encargo real se acerca.
- [Quitar un entregable o una orden puede dejar el encargo sin precio, o que lo pierda al marcarlo o desmarcarlo,
  porque un subtotal menor puede no dar importes exactos aunque el mayor los diera] → Aceptado por el usuario el
  24/12/2026: solo pasa con horas del orden de 10^24, sin urgencia ya pasaba, y comprobarlo haría que quitar algo
  pudiera fallar.
- [Hasta E4-H2, el contrato de un encargo urgente sale incompleto] → Aceptado por el usuario: no se envían
  contratos urgentes reales hasta entonces, y una nota del README de E4 lo dice (E4-H1.T3).
- [E5-H1 cambia los mismos ficheros] → E4-H1.T3 no empieza hasta que esté en `main` y se traiga con un merge. Si
  algo de este diseño ya no encaja, se actualiza con `/openspec-update-change`.

## Migration Plan

Al arrancar, la migración 7 se aplica en su transacción, con copia previa de la base de datos. Para volver atrás se
recupera esa copia: la versión anterior de la herramienta no abre una base de datos en la versión 7.
