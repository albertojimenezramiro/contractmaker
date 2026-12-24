# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- `Job` ya calcula todos los valores: `Deliverable.amount()`, `subtotal()`, `vat()`, `total()`, los
  pagos y los plazos. `Deliverable.short_name` es el que tenía el catálogo al añadirlo y se guarda
  con el encargo: CA-5 no pide código nuevo, solo usar ese dato.
- `Contract` es lo único que recibe la plantilla y no lleva nada de las órdenes. Tiene sueltos el
  total, los pagos y los plazos, que usan las condiciones particulares.
- El apartado «Presupuesto» ya empieza página (`h1.new-page`) y lleva la frase de la validez.
  Detrás, «Condiciones generales» empieza otra: la tabla tiene una página para ella sola.
- `body` lleva `overflow-wrap: anywhere`, que permite cortar una palabra en cualquier punto.
- El texto de la plantilla `.odt` no incluye la tabla: el presupuesto era un objeto incrustado.

**Prueba desechable del 23/12/2026**, con la plantilla y el CSS de E3-H1, la imagen de test y el
nombre corto más largo del catálogo de ejemplo (65 letras). Es el final de la tabla con 10
entregables, en px; la página acaba en 1047:

| Letra | Notas en minúsculas | Notas en mayúsculas | 140 «W» seguidas |
|---|---|---|---|
| 12 pt | 989 | no cabe | no cabe |
| 11 pt | 933 | no cabe | no cabe |
| 10 pt | 877 | 877 | no cabe |
| 9 pt | 688 | 821 | 954 |

- Son con 0,1 cm de relleno en las celdas. Con 0,05 cm, a 10 pt siguen sin caber las 140 «W».
- Sin `white-space: nowrap`, «1.234,56 €» se parte en dos líneas cuando el concepto es muy ancho, por
  el `overflow-wrap` de `body`.
- El presupuesto del contrato 20240024 ya va con una letra bastante menor que la del texto.

## Goals / Non-Goals

**Goals:**

- Que el presupuesto y las condiciones particulares no puedan dar valores distintos.
- Que la estimación no pueda llegar a la plantilla, y no solo que hoy no se pinte.
- Que quepa de 1 a 10 entregables con las notas y los plazos que fija la spec.

**Non-Goals:**

- El recargo por urgencia y el presupuesto sin plazo de cambios (E4). Con un encargo urgente entra
  una fila y sale otra: la altura no cambia.
- Que quepa con cualquier nombre corto que escriba el diseñador en su catálogo (ver Risks).
- Copiar el aspecto del presupuesto actual: sus columnas y sus títulos los cambia RF-28.

## Decisions

### 1. `QuoteSummary` dentro de `Contract`

En `domain/contract.py`, dos `@dataclass(frozen=True)`:

- `QuoteLine(short_name, note, amount)`: la línea de un entregable.
- `QuoteSummary(lines, subtotal, vat, total, deposit, final_payment, turnaround_days,
  revision_days)`: el «Presupuesto simplificado» del glosario, con su identificador.

`Contract` gana `quote_summary` y pierde `total`, `deposit`, `final_payment`, `turnaround_days` y
`revision_days`, que pasan a él. Las condiciones particulares los leen de ahí: hay un solo valor de
cada uno, y CA-3 («los mismos valores») se cumple por construcción. `Job.contract` lo rellena con los
métodos que ya tiene; no hay cálculos nuevos ni redondeos.

`ContractDeliverable` no cambia: es la cláusula «Entregables», con la descripción completa.

- **Alternativa:** añadir a `Contract` solo las líneas, el subtotal y el IVA. Toca menos código, pero
  deja el presupuesto repartido y sin el nombre que le da el glosario, y E4 tiene que añadirle el
  recargo.
- **Alternativa:** poner el nombre corto y el importe en `ContractDeliverable`. Mezcla dos partes del
  contrato que muestran textos distintos del mismo entregable, que es justo la confusión de la que
  avisa el ticket.

### 2. La tabla, en la plantilla

Una `<table>` detrás de la frase de la validez: cabecera, una fila por línea y una por cada uno de los
siete valores. El concepto es «{nombre corto}. {nota}», o solo el nombre corto si no hay nota. Los
importes y los plazos se escriben con los filtros que ya existen (`amount`, `working_days`). Los
títulos van escritos en la plantilla, como los de la página del encargo; «IVA (21 %)» también, porque
RF-28 fija ese texto. «Total» va en negrita, como en la página y en el presupuesto actual.

`StrictUndefined` y el escape de los datos ya cubren los campos nuevos.

### 3. Letra de 9 pt, siempre, y sin partir

Con 9 pt y 0,1 cm de relleno cabe el peor caso de la prueba, con 93 px libres. Es el mayor de los
tamaños probados que lo consigue. Va fijo: el contrato sale igual con 1 que con 10 entregables.

Además, `break-inside: avoid` en la tabla: con el tamaño elegido no actúa, pero si un nombre corto
propio la hiciera más alta, pasaría entera a la página siguiente en vez de partirse, mientras quepa en
una. La columna del importe lleva `white-space: nowrap` y va a la derecha.

- **Alternativa:** 10 pt, que se lee mejor. Una nota rara, de una sola palabra muy ancha, partiría el
  presupuesto sin avisar.
- **Alternativa:** un tamaño según el número de entregables. Más reglas y más casos que probar para
  ganar un punto de letra.

### 4. Cómo se prueba

- **Líneas enteras.** El nombre corto es el principio de la descripción completa, así que buscar el
  texto no distingue uno de otra. Los tests leen la tabla del HTML por filas y comparan la lista
  completa de filas, de la cabecera al plazo de cambios. El entregable de prueba tiene una descripción
  distinta de su nombre corto.
- **El texto fijo.** El test que compara con el `.odt` deja fuera la tabla, que no está en él, y sigue
  sin admitir ningún otro texto suelto.
- **Lo que no se revela.** Sobre el HTML entero, atributos incluidos, con horas y tarifas que no salen
  en ningún otro dato (por ejemplo, 3,37 horas a 23,71 €/h), y buscando cada una en los dos formatos,
  con coma y con punto.
- **Una página.** Con `Page.anchors`, de 1 a 10 entregables: el título, la frase, la tabla y su última
  fila están en una sola página, la misma, y dentro de los márgenes. Un control con la letra a 12 pt
  demuestra que el test puede fallar. Otro test, con un nombre corto propio que no cabe junto al
  título, comprueba que la tabla no se parte (decisión 3). Los tests de maquetación de E3-H1 pasan a llevar también las
  líneas del presupuesto.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

Las 1, 2 y 4 aplican ADR-0003, ADR-0012 y ADR-0023; la 3 es CSS y se cambia en una línea. Ninguna
toca datos guardados ni dependencias, ni fija una regla para otras historias: ninguna pide un ADR.

### Criterios, scenarios y tests

Todos los scenarios son de `contracts` y los cierra E3-H2.T1.

| Criterio | Scenario | Test |
|---|---|---|
| CA-1 | «El presupuesto tiene una línea por entregable» | dominio; integración; interfaz |
| CA-2 | «De las líneas se llega al total» | dominio; integración; interfaz |
| CA-3 | «El presupuesto muestra los pagos y los plazos» y «El anticipo y el último pago no se intercambian» | dominio; integración; interfaz el primero |
| CA-4 | «El cliente no ve cómo se ha estimado el precio» | integración; interfaz |
| CA-5 | «Un nombre corto cambiado en el catálogo solo afecta a los entregables nuevos» | interfaz, con la herramienta reiniciada y el catálogo cambiado |
| CA-6 | «Un entregable de 0 € también tiene su línea» | dominio; integración; interfaz |
| CA-7 | «El presupuesto nunca se parte entre dos páginas» y «Las notas más anchas tampoco parten el presupuesto» | integración; revisión visual |

## Risks / Trade-offs

- [Un nombre corto propio mucho más largo que los del ejemplo puede hacer que la tabla no quepa junto a
  su título] → Aceptado: con notas normales quedan unos 9 cm libres con 10 entregables. No se limita la
  longitud en el catálogo, que ningún requisito pide.
- [Con 10 entregables, algunas notas de 140 caracteres llevan la tabla entera a la página siguiente, y
  el título se queda solo con la frase de la validez: palabras largas de «W» separadas por espacios,
  rayas «—» o puntos suspensivos seguidos, o 140 «W» con un plazo de cambios de 100 días] → Aceptado
  (revisión adversarial, 23/12/2026): son textos que no se escriben en una nota, y la tabla no se parte
  ni se corta. La spec garantiza la página única solo para lo que miden los tests.
- [9 pt es una letra pequeña junto a los 12 pt del texto] → Es mayor que la del presupuesto actual, y
  se revisa a la vista al cerrar el ticket.
- [E3-H1 sigue abierta y sus tickets pendientes pueden tocar `Contract` y sus tests] → Los cinco campos
  se mueven en la primera tarea, y el código de E3-H1 se trae con un merge antes de cerrar.
