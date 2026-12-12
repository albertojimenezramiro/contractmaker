# Proposal

## Why

I0 tiene que dejar comprobadas, antes de E1, las decisiones de arquitectura que no se
pudieron comprobar sobre el papel. I0-T1 e I0-T2 cubrieron con tests automáticos todo lo
que se puede automatizar. Quedan las comprobaciones que ADR-0010 deja como mediciones
manuales y que el ticket I0-T3
(`docs/backlog/I0-esqueleto-andante/tickets/I0-T3-comprobaciones-manuales-mediciones.md`)
pide para I0: el tiempo de la lista con 500 encargos (RNF-6), que la herramienta no se
abre desde fuera de la red local (RNF-8) y que los formatos españoles no dependen del
idioma del navegador (RNF-10).

## What Changes

- **Hoja de mediciones (ADR-0010):** se crea `docs/prd/mediciones-rnf.md`, donde se
  anotan la fecha, la condición y el resultado de cada medición manual de los RNF. Las de
  I0 son las primeras.
- **RNF-6:** se mide con Chrome el tiempo hasta ver completa la lista de 500 encargos de
  prueba, y dónde se va el tiempo (servidor, carga de la página y pintado de la tabla).
  Los encargos se cargan con un script de un solo uso, fuera del repositorio.
- **RNF-8:** con la herramienta arrancada con `start.sh`, el diseñador intenta abrirla
  desde un móvil con datos móviles.
- **RNF-10:** la pantalla de I0 no tiene campos de números ni de fechas, así que la regla
  de ADR-0010 se comprueba con una prueba de concepto en la rama `poc/i0-t3-formatos`,
  que no se fusiona: «0,2» y «dd/mm/aaaa» escritos con un navegador en inglés, y el
  calendario de `ui.date` en castellano.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

Ninguna. El cambio no modifica el comportamiento del producto (`skip_specs: true`).

## Impact

- **Ficheros nuevos:** `docs/prd/mediciones-rnf.md` y las capturas de la prueba de
  concepto en `docs/prd/mediciones/rnf-10/`.
- **Ficheros modificados:** el ticket I0-T3 (criterios, evidencia y la redacción del
  criterio de RNF-10, que se comprueba con la prueba de concepto).
- **Sin código del producto:** la prueba de concepto vive en su rama y el script de los
  500 encargos queda fuera del repositorio.
- **Si una medición falla:** se aplica el disparador del ADR que la pide antes de empezar
  E1 (README de I0).
