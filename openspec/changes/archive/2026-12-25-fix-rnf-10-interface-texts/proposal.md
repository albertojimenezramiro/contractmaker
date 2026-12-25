# Proposal

## Why

RNF-10 pide 0 textos o formatos fuera del castellano o del formato español, y la revisión de la interfaz
del 24/12/2026 (`docs/prd/mediciones-rnf.md`, hallazgo AR-7 de E3-H3.T3) encontró dos: la página de error
de una dirección que no existe sale en inglés («This page doesn't exist.»), y la cabecera del calendario de
la fecha de comienzo pone el mes antes del día («Vie, Dic 25»). Es el Bug anotado como pendiente en el
README de E3.

## What Changes

- Una dirección que no existe muestra «Esta página no existe.» y el enlace «← Encargos», sin códigos ni
  nombres de excepciones.
- Una página que falla al pintarse muestra un aviso en castellano en lugar de «Server error», y el detalle
  técnico va solo al registro. No estaba en la medición: es la misma página de la librería, con el mismo
  defecto.
- El calendario deja de mostrar la cabecera con la fecha. La fecha elegida se sigue viendo en el campo,
  como «dd/mm/aaaa».

## Capabilities

### New Capabilities

- `error-pages`: lo que ve el diseñador cuando la dirección no existe o la página no se puede mostrar.

### Modified Capabilities

- `jobs`: se añade que el calendario de la fecha de comienzo no muestra fechas fuera del formato español.

## Impact

- **Código:** un módulo nuevo en `contractmaker/ui/`, `contractmaker/app.py`, que lo registra,
  `ui/base.py` (`DateField`) y `dev/component_catalog.py`.
- **Tests:** `tests/ui`, y un test en `tests/browser` para el calendario.
- **Dependencias y datos:** ninguno.
- **Documentación, con la aprobación del usuario:** `docs/interfaz.md`, una fila nueva en
  `docs/prd/mediciones-rnf.md` y el README de E3, que pierde la nota del Bug (N-BUG-2).
- **Fuera de este cambio:** los mensajes del terminal; el texto en inglés que la librería muestra en un
  navegador sin JavaScript, con el que la herramienta no funciona de ningún modo.
