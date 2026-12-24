# Proposal

## Why

Cuando un cliente pide el trabajo antes de lo que propone el diseñador, el precio tiene que cubrir el
esfuerzo de adelantarlo, y hoy la herramienta no sabe que un encargo es urgente. La historia E4-H1
(`docs/backlog/E4-ofertas-urgentes/E4-H1-poner-precio-a-un-encargo-urgente.md`) pide marcarlo y que el
precio y el plazo de cambios lo tengan en cuenta sin escribir nada a mano (RF-13, RF-17, RF-19, RF-21,
RF-35, RF-37, RF-40).

## What Changes

Por ticket, en su orden de implementación:

- **E4-H1.T1 · Dominio.** Un encargo se marca y se desmarca como urgente mientras no tenga el PDF
  generado. Si es urgente, lleva un recargo del 50 % del subtotal, que entra en la base del IVA, y su
  plazo de cambios es 0. Además, unas horas solo se aceptan si el encargo se puede calcular también como
  urgente, para que marcarlo no falle nunca. Solo afecta a horas del orden de 10^24.
- **E4-H1.T2 · Persistencia.** La marca se guarda con el encargo, y los encargos anteriores quedan como
  no urgentes (migración a la versión 7).
- **E4-H1.T3 · Interfaz.** La página del encargo tiene una casilla «Urgente» que se guarda al momento.
  La línea «Recargo por urgencia (50 %)» aparece y desaparece con ella, y los importes, el plazo de
  cambios y el total de la lista se ponen al día.
- **E4-H1.T4 · Interfaz.** Una ventana atrasada no quita la marca y se pone al día. Con «PDF generado»,
  la marca se ve pero no se cambia; de vuelta en preparación, se conserva y se puede cambiar.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `calculations`: entra el recargo por urgencia, y cambian el IVA, el importe total y el plazo de cambios
  de un encargo urgente.
- `jobs`: marcar y desmarcar la urgencia, el total de la lista, dos ventanas y el bloqueo con «PDF
  generado»; el aviso de cambio no guardado cubre también la marca.
- `estimates`: el recargo en los importes de la página, que se ponen al día con la marca, y las horas
  cuyo importe no se puede calcular.
- `job-storage`: la marca se conserva, y el esquema pasa a la versión 7.

## Impact

- **Código modificado:** `domain/calculation.py`, `domain/job.py`, `persistence/migrations.py`,
  `persistence/sqlite_repository.py`, `persistence/memory_repository.py`, `ui/job_amounts.py`,
  `ui/job_page.py` y `dev/component_catalog.py`.
- **Código nuevo:** `ui/rush_mark.py`, con el componente `RushMark`.
- **Datos:** una columna nueva en `jobs`, con copia previa de la base de datos (ADR-0016).
- **Documentación, con la aprobación del usuario:** la guía de interfaz (el patrón de la casilla y las
  tablas de componentes), una nota en el README de E4 y la medición de RNF-5.
- **Sin dependencias nuevas.**
- **Depende de E5-H1:** E4-H1.T1 y E4-H1.T2 se pueden hacer ya. Antes de E4-H1.T3, E5-H1 tiene que estar
  en `main` y traerse con un merge: las dos cambian `job_page.py`, y CA-16 usa «Poner en preparación».
- **Límite hasta E4-H2:** el contrato de un encargo urgente sale con los importes del recargo, pero sin
  su línea, con un plazo de cambios de 0 días y sin la cláusula «Urgencias». Hasta entonces no se envían
  contratos urgentes reales.
- **Fuera de este cambio:** el contrato urgente (E4-H2), el plazo de realización acordado (E4-H3) y el
  plazo de cambios manual (E6).
