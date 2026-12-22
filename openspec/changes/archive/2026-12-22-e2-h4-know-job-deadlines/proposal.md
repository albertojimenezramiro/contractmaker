# Proposal

## Why

Con E2-H3, el encargo tiene precio, pero no tiene plazos: el diseñador sigue sumando a mano
las horas y dividiéndolas entre 8 para saber cuántos días comprometer con el cliente. La
historia E2-H4 (`docs/backlog/E2-estimar-precio-y-plazo/E2-H4-conocer-los-plazos-del-encargo.md`)
pide ver el total de horas del encargo, el plazo de realización y el plazo de cambios que
salen de ellas, calculados como dicen RF-18 y RF-19 y puestos al día con cada cambio
confirmado, sin escribir nada a mano (RF-18, RF-19, RF-21, RF-35, RNF-3, RNF-5).

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E2-H4.T1 · El total de horas y los plazos del encargo.** El encargo da su total de
  horas (la suma de las horas de todas sus órdenes, también las de 0 €/h), su plazo de
  realización (el total entre 8, redondeado hacia arriba, en días laborables) y su plazo de
  cambios (el doble del de realización). El redondeo del plazo está en `calculation.py`,
  como el de los importes (ADR-0012).
- **E2-H4.T2 · Ver los plazos del encargo.** La página del encargo muestra, junto al bloque
  del precio de E2-H3, el total de horas, el plazo de realización y el plazo de cambios, con
  su singular y su plural («1 hora», «5 días laborables»), que solo se leen.
- **E2-H4.T3 · Recalcular los plazos con cada cambio.** Al confirmar un cambio de horas, al
  quitar un entregable o al quitar una orden, el total de horas y los plazos se ponen al
  día solos, sin volver a dibujar la página y en 1 segundo o menos con 10 entregables de 12
  órdenes. Se enganchan al aviso de `JobSaver` que deja E2-H3.T3.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `calculations`: se añaden el total de horas, el plazo de realización y el plazo de
  cambios del encargo, con su redondeo (RF-18, RF-19, RNF-3).
- `estimates`: el total de horas y los plazos se ven en la página del encargo, se ponen al
  día solos con cada cambio confirmado y no se escriben a mano (RF-18, RF-19, RF-21, RF-35,
  RNF-5).

## Impact

- **Código modificado:** `contractmaker/domain/calculation.py` (las reglas del plazo de
  realización y del de cambios); `contractmaker/domain/job.py` (`total_hours()`,
  `turnaround_days()` y `revision_days()` del encargo); `contractmaker/domain/formats.py`
  (las horas y los días con su singular y su plural); `contractmaker/ui/job_page.py`, con
  el bloque nuevo; y `dev/component_catalog.py`.
- **Código nuevo:** `contractmaker/ui/job_deadlines.py`, con el componente `JobDeadlines`.
- **Datos:** ninguno. Las horas ya se guardan y los plazos no se guardan (ADR-0014): no hay
  migración.
- **Documentación:** `docs/glossary.md`, con el término «Total de horas» (`total_hours`);
  `docs/interfaz.md`, con `JobDeadlines` en la tabla de componentes (C-UI-5); y
  `docs/prd/mediciones-rnf.md`, con la medición de RNF-5 de los plazos. Todo con la
  aprobación del usuario.
- **Sin dependencias nuevas.**
- **Depende de E2-H3 y de E2-H2:** E2-H4.T2 necesita el bloque del precio (E2-H3.T2) y los
  datos de prueba de los contratos 20240024 y 20230023 (E2-H3, tarea 1.2); E2-H4.T3, el
  aviso de `JobSaver` (E2-H3.T3). CA-1 y CA-2 necesitan añadir órdenes (E2-H2.T3), y CA-6,
  quitarlas (E2-H2.T4). La rama sale del propose de E2-H3, y el código de E2-H3 llega con un
  merge, no con un rebase.
- **Fuera de este cambio:** el plazo de cambios a 0 en un encargo urgente y el plazo de
  realización manual (RF-19, RF-38, E4); el plazo de cambios manual (RF-20, E6); los plazos
  en el PDF (E3); y la página en solo lectura con «PDF generado» (E3, E5).
