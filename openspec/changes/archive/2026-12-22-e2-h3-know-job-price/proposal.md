# Proposal

## Why

Desde E2-H1 y E2-H2, cada entregable tiene sus órdenes, sus horas y su importe, pero el
encargo no tiene precio: el total de la lista es siempre 0,00 € y la página no muestra
ni el subtotal ni el IVA ni los pagos. La historia E2-H3
(`docs/backlog/E2-estimar-precio-y-plazo/E2-H3-conocer-el-precio-del-encargo.md`) pide
ver el subtotal, el IVA, el total, el anticipo y el último pago del encargo, calculados
como dice RF-17 y puestos al día con cada cambio confirmado, sin escribir nada a mano
(RF-17, RF-21, RF-35, RNF-3, RNF-5).

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E2-H3.T1 · Los importes del encargo.** El encargo da su subtotal (la suma de los
  importes de sus entregables), su IVA al 21 % del subtotal, su total (subtotal más IVA),
  su anticipo al 50 % del total y su último pago (el total menos el anticipo). El IVA y el
  anticipo se redondean al céntimo con el medio céntimo hacia arriba, en `calculation.py`,
  y los dos pagos suman siempre el total. `job_total` deja de devolver siempre 0,00 € y
  pasa a ser `job.total()`, así que el total de la lista es ya el del encargo.
- **E2-H3.T2 · Ver el precio del encargo.** La página del encargo muestra, en un bloque
  propio, el subtotal, el IVA, el total en negrita, el anticipo y el último pago, que solo
  se leen. La lista de encargos muestra el total de cada uno.
- **E2-H3.T3 · Recalcular el precio con cada cambio.** Al confirmar un cambio de horas, al
  quitar un entregable o al quitar una orden, los importes del encargo se ponen al día
  solos, sin volver a dibujar la página y en 1 segundo o menos con 10 entregables de 12
  órdenes. El aviso sale de `JobSaver`, por el que pasa todo cambio confirmado de la
  página, y lo podrá reutilizar E2-H4 para los plazos.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `calculations`: el importe total de un encargo deja de ser siempre 0,00 € y se añaden
  el subtotal, el IVA, el anticipo y el último pago, con su redondeo (RF-17, RNF-3).
- `estimates`: el precio del encargo se ve en su página, se pone al día solo con cada
  cambio confirmado y no se escribe a mano (RF-17, RF-21, RF-35, RNF-5).
- `jobs`: la lista de encargos muestra el total calculado de cada encargo (RF-5, RF-17).

## Impact

- **Código modificado:** `contractmaker/domain/calculation.py` (las reglas del IVA y del
  anticipo; sale `job_total`); `contractmaker/domain/job.py` (`subtotal()`, `vat()`,
  `total()`, `deposit()` y `final_payment()` del encargo); `contractmaker/ui/job_list.py`,
  que usa `job.total()`; `contractmaker/ui/job_saver.py`, que avisa de cada cambio
  guardado; `contractmaker/ui/job_page.py`, con el bloque nuevo; y
  `dev/component_catalog.py`.
- **Código nuevo:** `contractmaker/ui/job_amounts.py`, con el componente `JobAmounts`.
- **Datos:** ninguno. Los importes no se guardan (ADR-0014): no hay migración.
- **Documentación:** `docs/interfaz.md`, con `JobAmounts` y el patrón de poner al día lo
  calculado al guardar, con la aprobación del usuario (C-UI-5);
  `docs/prd/mediciones-rnf.md`, con las mediciones de RNF-5 y RNF-6 que esperaban al total
  del encargo.
- **Sin dependencias nuevas.**
- **Depende de E2-H2:** E2-H3.T2 y E2-H3.T3 se cierran con el catálogo de 29 órdenes y con
  añadir y quitar órdenes en la página (E2-H2.T2, E2-H2.T3 y E2-H2.T4). El código de E2-H2
  llega a esta rama con un merge, no con un rebase.
- **Fuera de este cambio:** el total de horas y los plazos (E2-H4); el recargo por
  urgencia (RF-37, E4), que se sumará al subtotal antes del IVA; el presupuesto del PDF
  (E3); y la página en solo lectura con «PDF generado» (E3, E5).
