# Proposal

## Why

El diseñador pacta a veces con un cliente un precio por hora distinto en una orden de trabajo, y hoy
solo puede conseguirlo falseando las horas o cambiando el catálogo, que afecta a los encargos nuevos. La
historia E6-H1 (`docs/backlog/E6-ajustar-lo-negociado/E6-H1-ajustar-la-tarifa-a-lo-negociado.md`) pide
cambiar la tarifa de una orden en un encargo (RF-16, RF-39).

## What Changes

Por ticket, en su orden de implementación:

- **E6-H1.T1 · Dominio.** La tarifa de una orden se cambia en todos los entregables del encargo que la
  tienen, sin tocar sus horas, mientras el encargo no tenga el PDF generado. Una tarifa no válida, o que
  deje el encargo sin precio, se rechaza.
- **E6-H1.T2 · Interfaz.** La tarifa de cada orden pasa de texto a un campo, que se guarda al salir de
  él. Al cambiarla se ponen al día todos los entregables, los importes del encargo y la lista.
- **E6-H1.T3 · Interfaz.** Una tarifa no válida en pantalla impide generar el contrato, y con «PDF
  generado» la tarifa se lee pero no se cambia.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `estimates`: cambiar la tarifa en la página; lo que un encargo conserva de una orden pasa a incluir la
  tarifa pactada, y la tarifa entra entre lo que mueve los importes.
- `jobs`: la tarifa de un encargo con «PDF generado» y una ventana atrasada.
- `contracts`: una tarifa no válida impide generar, y el contrato sale con los importes nuevos.
- `job-storage`: la tarifa pactada se conserva tras un cierre forzado.

## Impact

- **Código modificado:** `domain/job.py`, `domain/formats.py`, `ui/base.py`, `ui/estimate.py` y
  `dev/component_catalog.py`.
- **Datos:** sin migración. La tarifa de cada orden de un encargo ya se guarda.
- **Documentación, con la aprobación del usuario:** la guía de interfaz (la pieza `RateField` y el patrón
  de la tarifa).
- **Sin dependencias nuevas.**
- **E4-H3, en curso:** toca `job.py`, la guía de interfaz y el catálogo de estados. No bloquea; habrá que
  resolver conflictos al traer `main`.
- **Fuera de este cambio:** el plazo de cambios manual (E6-H2).
