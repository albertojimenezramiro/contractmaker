# Proposal

## Why

La lista de encargos que dejaron I0 y E1-1 solo enseña el número, el cliente y el
estado, y sin encargos muestra una tabla vacía sin decir nada. La historia E1-H2
(`docs/backlog/E1-crear-encargo/E1-H2-ver-la-lista-de-encargos.md`) pide que el
diseñador que vuelve a la herramienta vea cada encargo con sus seis datos sin abrirlo,
del número más alto al más bajo; que la lista vacía lo diga y le lleve a crear uno, y
que aguante 500 encargos en 2 segundos o menos (RF-5, RF-6, RNF-6). Es lo que necesita
E1-H3 para abrir un encargo desde su fila.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E1-H2.T1 · El encargo da su importe total y la fecha de su último PDF.** El dominio
  calcula el importe total de un encargo en el módulo de cálculo; mientras el encargo no
  tenga entregables, es 0,00 €. El encargo tiene la fecha de su último PDF, vacía
  mientras no se haya generado ninguno. La fecha solo vive en el dominio: no se guarda
  hasta E3, que es quien la produce (anotado en «Pendiente de E1-H2» del README de E3).
  El dominio también sabe escribir un importe como «1.234,56 €».
- **E1-H2.T2 · La lista de encargos con sus seis datos.** Cada fila muestra el número, el
  cliente, el proyecto, el importe total, la fecha del último PDF («sin generar» si no
  hay) y el estado. Sin encargos, en el sitio de la lista se ve «Todavía no hay encargos.
  Crea el primero con el formulario de arriba.», que desaparece al crear el primero. Los
  textos largos se parten en varias líneas, la cabecera se queda fija y la lista muestra
  los 500 encargos sin paginar. Estrena las piezas base `EmptyState`, `StatusBadge` y
  `Amount`; `Amount` se adelanta de E2 a E1-H2 en la guía de interfaz. Se repite la
  medición de RNF-6 con los seis datos.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `jobs`: la lista de encargos pasa a mostrar los seis datos de RF-5, con los scenarios
  de CA-1, CA-2, CA-5, CA-6, CA-7 y CA-8; se añade la lista vacía (RF-6, CA-3 y CA-4) y
  la fecha del último PDF del encargo.
- `calculations`: se añade el importe total del encargo, calculado por el dominio
  (ADR-0014), y cómo se escribe un importe para el diseñador («1.234,56 €», RNF-10).

## Impact

- **Código nuevo:** las piezas `EmptyState`, `StatusBadge` y `Amount` en
  `contractmaker/ui/base.py`.
- **Código modificado:** `contractmaker/domain/job.py`,
  `contractmaker/domain/calculation.py`, `contractmaker/domain/formats.py`,
  `contractmaker/ui/job_list.py`, `dev/component_catalog.py`.
- **Datos:** sin cambios en el esquema. La fecha del último PDF no se guarda todavía.
- **Documentación:** `docs/interfaz.md` (la «Primera vez» de `Amount` pasa a E1-H2;
  los colores de `StatusBadge`, si se aprueban), `docs/glossary.md` (el término «fecha
  del último PDF», si se aprueba), `docs/prd/mediciones-rnf.md` (la medición de RNF-6
  con los seis datos).
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** abrir un encargo desde su fila y la página del encargo
  (E1-H3); guardar la fecha del último PDF y mostrar una fecha real en la lista (E3); el
  cálculo del total con entregables, IVA y recargo (E2).
