# Proposal

## Why

El contrato que genera E3-H1 tiene el apartado «Presupuesto» con solo su título y la frase de la
validez: el cliente ve el importe total en las condiciones particulares, que le remiten al
presupuesto «para más detalle», y ahí no hay nada. La historia E3-H2
(`docs/backlog/E3-generar-contrato-pdf/E3-H2-detallar-el-precio-en-el-contrato.md`) pide que
detalle lo que cuesta cada entregable y cómo se llega al total, sin revelar las horas ni las
tarifas del diseñador (RF-28, RF-33).

## What Changes

La historia tiene un solo ticket:

- **E3-H2.T1 · El presupuesto en el contrato.** Bajo la frase de la validez, una tabla con las
  cabeceras «Concepto» e «Importe»:
  - una línea por entregable, en su orden, con el nombre corto de su tipo, su nota y su importe sin
    IVA, también si es de 0,00 €;
  - «Subtotal», «IVA (21 %)» y «Total»;
  - «Anticipo», «Último pago», «Plazo de realización» y «Plazo de cambios», con los mismos valores
    que las condiciones particulares.

  La tabla no enseña nada de la estimación y nunca se parte entre dos páginas.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `contracts`: se añade el presupuesto simplificado, lo que no puede mostrar y que cabe en una
  página (RF-28, RF-33, RF-39, RNF-4). La capability la crea el cambio `e3-h1-generate-contract`,
  que se archiva antes que este; ninguno de sus requisitos cambia.

## Impact

- **Código modificado:** `contractmaker/domain/contract.py` y `contractmaker/domain/job.py` (el
  contrato lleva su presupuesto ya calculado); `contractmaker/contract_pdf/template.html` y
  `contract.css` (la tabla).
- **Datos:** ninguno. El nombre corto de cada entregable ya se guarda con el encargo y los importes
  no se guardan (ADR-0014): no hay migración.
- **Documentación:** `docs/glossary.md`, con el identificador de la línea del presupuesto en
  «Presupuesto simplificado», con la aprobación del usuario.
- **Sin dependencias nuevas.**
- **Depende de E3-H1:** la rama sale de `e3/e3-h1-generate-contract` con T1 a T3 terminados y T4
  implementado. Para empezar basta con E3-H1.T2; para cerrar hace falta E3-H1.T5, porque los
  criterios se recorren generando el contrato desde la página.
- **Fuera de este cambio:** la línea del recargo por urgencia y quitar el plazo de cambios en un
  encargo urgente (RF-28, RF-37, E4); la firma y que «Conformidad» no se parta (E3-H3).
