# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- `Job` ya da todo calculado (E4-H1.T1): `rush_surcharge()` es `None` si el encargo no es urgente y un importe,
  que puede ser 0,00 €, si lo es; el IVA, el total y los pagos ya cuentan el recargo, y `revision_days()` da 0.
- La plantilla solo recibe `Contract`, y las condiciones particulares y el presupuesto leen los importes y los
  plazos del mismo `QuoteSummary`: no pueden dar valores distintos.
- `StrictUndefined` hace fallar la generación si se escribe un dato que falta. Una comparación con `none` no
  falla: un dato que falta cuenta como «no es `none`».
- El texto de la cláusula está en el `.odt` de la plantilla actual, igual que en CA-1. El test que compara el
  contrato con el `.odt` hoy la quita.
- «Urgencias» sale siempre en las condiciones generales: buscar la palabra no prueba nada.

**Prueba desechable del 25/12/2026**, con la plantilla cambiada como en la decisión 2, sin tocar el CSS: contratos
urgentes de 1 a 10 entregables, con toda la documentación, notas de 140 caracteres y nombres de 100, con
espacios y de una sola palabra. Ningún texto fuera de los márgenes ni título solo, también al mover los saltos de
página con 1 y con 10 entregables, y el presupuesto y «Conformidad», enteros en una página. El ticket sigue en
talla M.

## Goals / Non-Goals

**Goals:**

- Que la cláusula, el párrafo del plazo de cambios y las dos filas del presupuesto dependan de un solo dato.
- Que un error en cualquiera de ellos haga fallar un test que compara el contrato entero.

**Non-Goals:**

- Cambiar el CSS, los cálculos o la página del encargo.
- El plazo de realización acordado (E4-H3): el contrato ya escribe el que le dé el encargo.

## Decisions

### 1. `QuoteSummary` gana `rush_surcharge`, y ese dato dice si el contrato es urgente

`rush_surcharge: Decimal | None`, entre `subtotal` y `vat`, con lo que da `Job.rush_surcharge()`. `None` significa que
el encargo no es urgente; 0,00 € es un recargo que se tiene que ver. `revision_days` sigue siendo 0 en un urgente y
la plantilla no lo escribe.

- **Alternativa:** añadir además `is_rush` a `Contract`. Se lee mejor en la plantilla, pero son dos datos que dicen
  lo mismo y que un contrato construido a mano podría llevar en contradicción: cláusula sin recargo o al revés, que
  es el error del 20240024.
- **Alternativa:** `revision_days: int | None`, con `None` en un urgente. Sería otro dato que dice lo mismo, y
  distinto del 0 que ya da `Job`.

### 2. La plantilla calcula `is_rush` una vez, al principio

`{% set is_rush = contract.quote_summary.rush_surcharge is not none %}`, y cuatro condiciones con esa variable: la
cláusula, el párrafo del plazo de cambios, la fila del recargo y la fila «Plazo de cambios». El texto de la cláusula se
copia del `.odt`, con «urgencias» en cursiva como allí. El título de la fila, «Recargo por urgencia (50 %)», va escrito en
la plantilla, como «IVA (21 %)»: RF-28 fija los dos.

Si faltara `rush_surcharge`, el contrato se tomaría por urgente, pero no llegaría a salir: la fila del recargo escribe ese
dato, y ahí falla.

- **Alternativa:** dos plantillas, o la cláusula en un fichero aparte. El resto del texto tiene que ser igual en los dos
  contratos, y con un solo fichero lo es por construcción.

### 3. Cómo se prueba

- **El texto entero, contra el `.odt`.** El test que ya lo compara pasa a hacerlo con el contrato urgente y con el que no lo
  es: del `.odt` se quita la cláusula en uno y el párrafo del plazo de cambios en el otro. Cubre a la vez el sitio, el texto
  y que no cambia nada más.
- **La tabla entera del presupuesto**, fila a fila, en los dos casos.
- **La marca y no el valor:** un encargo urgente con todas sus órdenes a 0 €/h.
- **La maquetación:** los tests que recorren de 1 a 10 entregables y los que mueven los saltos de página reciben también
  contratos urgentes. Sus controles ya existen.
- **Desde la página,** cuando E4-H1 esté en `main`: marcar la casilla, generar y mirar lo que llega al PDF; y CA-7 entero.
  Antes no se puede: ni la casilla ni la marca guardada están en esta rama.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

Las tres aplican ADR-0012, ADR-0014 y ADR-0023 y se deshacen en pocas líneas. Ninguna toca datos guardados, ficheros del
diseñador ni dependencias, ni fija una regla para otras historias: ninguna pide un ADR ni un cambio de la guía de interfaz.

### Criterios, scenarios y tests

Todos los scenarios son de `contracts` y los cierra E4-H2.T1.

| Criterio | Scenario | Test |
|---|---|---|
| CA-1 | «Las condiciones particulares llevan la cláusula “Urgencias”» | integración; interfaz |
| CA-2 | «El contrato urgente no da ningún plazo de cambios» | integración; interfaz |
| CA-3 | «El recargo por urgencia va entre el subtotal y el IVA» y «Un recargo de 0 € también tiene su línea» | dominio; integración; interfaz el primero |
| CA-4 | «En un encargo urgente, las dos partes dan los mismos importes» | dominio; integración; interfaz |
| CA-5 | «El resto del texto fijo no cambia con la urgencia» | integración |
| CA-6 | «El contrato urgente no tiene defectos de maquetación» | integración; revisión visual |
| CA-7 | «Al desmarcarlo y generar de nuevo, no queda nada de la urgencia» | interfaz |

## Risks / Trade-offs

- [Una condición equivocada no da ningún error, y la ve el cliente] → Los tests comparan el texto y la tabla enteros, en los
  dos casos, y el recorrido a mano abre los PDF.
- [E4-H1 aún puede cambiar] → Lo que usa este cambio es de E4-H1.T1, ya terminado y revisado. Si su revisión o la de los
  tickets que faltan lo tocara, llegaría con el merge de la tarea 1.4, y los tests de este cambio lo dirían.
- [La rama lleva los commits de E4-H1.T1 y su cambio de OpenSpec] → El pull request se abre cuando E4-H1 esté en `main`, y así
  solo enseña lo de esta historia. Hasta entonces, este cambio no toca nada de `openspec/changes/e4-h1-price-urgent-job/`.
