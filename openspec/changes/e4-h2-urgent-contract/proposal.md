# Proposal

## Why

En un encargo urgente, el cliente renuncia a pedir cambios y a reclamar por el resultado, y paga un recargo.
Si el contrato no lo dice, el diseñador se compromete a lo que no ha pactado; y si lo dice sin serlo, como
pasó con el 20240024, también está mal. Con E4-H1 un encargo ya puede ser urgente, pero su contrato sale con
los importes del recargo sin explicarlos, con un plazo de cambios de 0 días y sin la cláusula. La historia
E4-H2 (`docs/backlog/E4-ofertas-urgentes/E4-H2-enviar-un-contrato-con-las-condiciones-de-urgencia.md`)
completa ese contrato (RF-24, RF-27, RF-28).

## What Changes

Un solo ticket, **E4-H2.T1 · Dominio y Contrato**. El contrato de un encargo urgente:

- lleva la cláusula «Urgencias» en las condiciones particulares, con el texto de la plantilla actual, entre
  «Documentación requerida» y «Tarifa y forma de pago»;
- no da ningún plazo de cambios, ni en las condiciones particulares ni en el presupuesto;
- muestra en el presupuesto «Recargo por urgencia (50 %)», entre «Subtotal» e «IVA (21 %)».

El de un encargo que no es urgente sale como hasta ahora.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `contracts`: entran las condiciones de urgencia, y cambian los requisitos que dan por hecho que siempre hay
  plazo de cambios y nunca recargo: los datos del encargo, la concordancia de los plazos, el camino del
  subtotal al total, los pagos y plazos del presupuesto, y la maquetación.

## Impact

- **Código modificado:** `domain/contract.py`, `domain/job.py` y `contract_pdf/template.html`. El CSS no cambia.
- **Tests:** `tests/domain/test_contract.py`, `tests/integration/test_contract_pdf.py`,
  `tests/ui/test_contract_generation.py` y `tests/ui/test_contract_correction.py`.
- **Documentación:** se quita del README de E4 la nota sobre el contrato urgente incompleto, que añade E4-H1.T3.
- **Sin cambios** en la interfaz, en los datos guardados ni en las dependencias.
- **Depende de E4-H1.** El dominio, la plantilla y sus tests solo necesitan E4-H1.T1, que ya está en esta rama.
  Los tests desde la página, el recorrido a mano y la nota del README esperan a que E4-H1 esté en `main`.
- **Fuera de este cambio:** el plazo de realización acordado (E4-H3) y el plazo de cambios manual (E6).
