# Design

## Context

La pantalla de I0 crea encargos con el nombre del cliente y los lista con número,
cliente, proyecto y estado, sin calcular importes. El porqué está en `proposal.md`. Este
cambio no tiene specs: las mediciones no cambian el comportamiento del producto.

## Goals / Non-Goals

**Goals:**

- Medir RNF-6, RNF-8 y RNF-10 como dice el PRD y anotar cada resultado con su fecha en la
  hoja de mediciones.
- Resolver lo que ADR-0010 deja «No comprobado»: que NiceGUI pase la propiedad `locale`
  a `ui.date`.

**Non-Goals:**

- Volver a medir RNF-6 con entregables, órdenes y totales: se repite cuando E2 añada el
  total a la lista.
- Las demás mediciones manuales de ADR-0010 (RNF-1, RNF-2, RNF-4, RNF-5, RNF-9, RNF-11),
  que tocan cuando exista lo que miden.

## Decisions

### Hoja de mediciones

Un apartado por RNF, con la definición del PRD resumida (métrica, umbral, condición y
cómo se mide) y una tabla de mediciones: fecha, condición concreta (equipo, navegador,
versión de la herramienta), resultado y si cumple el umbral. Si este documento y el PRD
discrepan, manda el PRD, como en `mediciones-metricas.md`.

### RNF-6: lista de 500 encargos

- Un script del scratchpad crea con `SqliteJobRepository` 500 encargos (del 20260001 al
  20260500) en un directorio de datos temporal. La herramienta se arranca con
  `CONTRACTMAKER_DATA_DIR=<ese directorio> ./start.sh`.
- El «cronómetro» es Chrome sin interfaz, controlado por su protocolo de depuración: el
  tiempo va desde que se pide la página hasta que está pintada la fila del último
  encargo. Son tres pasadas con la caché vacía, y se anota cada una.
- Dónde se va el tiempo: `list_jobs` medido en el servidor con los mismos 500 encargos, y
  en Chrome el momento en que la página está cargada (`DOMContentLoaded`) y el de la
  última fila.
- Si pasa de 2 s, se aplica el disparador de ADR-0016: se mide dónde se va el tiempo y se
  revisa la persistencia o la vista.

### RNF-8: acceso desde fuera de la red local

El diseñador arranca la herramienta con `start.sh`, apaga el wifi del móvil y abre
`http://<IP pública>:8080` y `http://<IP local>:8080`. Las dos tienen que fallar. La IP
local no la exige RNF-8, que no pide impedir el acceso desde la misma red, pero confirma
que el puerto solo escucha en `127.0.0.1` (ADR-0013).

### RNF-10: formatos con un navegador en inglés

- La rama `poc/i0-t3-formatos` sale de `main` y no se fusiona, como `poc/d4-nicegui`.
  Tiene una página con tres elementos:
  - un campo de texto que convierte la coma decimal en `Decimal` y muestra el resultado;
  - un campo de fecha de texto `dd/mm/aaaa` que muestra la fecha interpretada;
  - un `ui.date` con `locale` en castellano (nombres de meses y días, y la semana
    empezando en lunes) pasado con `.props()`.
- Chrome se abre en inglés (`--lang=en-US`), se escribe «0,2» y «25/12/2026», se abre el
  calendario y se guarda una captura de cada paso en `docs/prd/mediciones/rnf-10/`.
- Si el `locale` no llega a `ui.date`, se anota y se busca el modo de pasarlo antes de
  E1. La regla de ADR-0010 permite prescindir del calendario («si lo hay»).
