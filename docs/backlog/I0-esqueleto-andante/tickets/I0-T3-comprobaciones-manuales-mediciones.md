# I0-T3 · Comprobaciones manuales y mediciones

**Estado:** hecho
**Origen:** [I0 · Esqueleto andante](../README.md)
**Depende de:** I0-T2
**Cambio de OpenSpec:** `openspec/changes/archive/2026-12-12-i0-t3-manual-checks`

## Qué

Las comprobaciones que piden una persona, un móvil o un navegador, y la hoja donde se
anotan sus resultados.

## Terminado cuando

- [x] Existe la hoja de mediciones de los RNF en `docs/prd/mediciones-rnf.md`, con la
  fecha y el resultado de cada medición (ADR-0010). *Con las mediciones de RNF-6, RNF-8
  y RNF-10.*
- [x] La lista de 500 encargos tarda 2 s o menos de extremo a extremo, y se anota dónde
  se va el tiempo (ADR-0016, RNF-6). *415, 432 y 415 ms con Chrome; casi todo es cargar
  el JavaScript de la interfaz. Se repite cuando E2 añada el total de cada encargo a la
  lista.*
- [x] Desde un móvil con datos, fuera de la red local, no se puede abrir la herramienta
  (ADR-0013, RNF-8). *Pixel 10a con Firefox: no carga ni con datos móviles ni con el
  wifi de la misma red.*
- [x] Con un navegador en inglés se escriben «0,2» y «dd/mm/aaaa», y el calendario sale
  en castellano (ADR-0010, RNF-10). Como la pantalla de I0 no tiene campos de números ni
  de fechas, se comprueba con una prueba de concepto que no se fusiona. *Rama
  `poc/i0-t3-formatos` (`00eeb2f`); capturas en `docs/prd/mediciones/rnf-10/`. Para E1:
  la cabecera del calendario pone el mes antes del día.*

## Revisión adversarial

No se pasa: el cambio no tiene código del producto. La prueba de concepto vive en su rama
y no se fusiona, y el script de los 500 encargos quedó fuera del repositorio. Sí se pasa
`/openspec-verify-change`.
