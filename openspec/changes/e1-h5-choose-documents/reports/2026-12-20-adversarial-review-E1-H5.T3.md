# Revisión adversarial · e1-h5-choose-documents · E1-H5.T3

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del ticket E1-H5.T3 (grupo 3 de `tasks.md`). El usuario aceptó el hallazgo tal como
está el 20/12/2026.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Dudoso | Dos descripciones que solo cambian en los espacios no cuentan como repetidas | Aceptado: anotado en `design.md` (decisión 4) |

**Clasificación:** «Dudoso», la evidencia es real, pero el escenario depende de algo que no
estaba escrito: si dos textos que solo cambian en los espacios son la misma descripción.
No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h5-choose-documents`; cambio `openspec/changes/e1-h5-choose-documents`;
  ticket E1-H5.T3 de
  `docs/backlog/E1-crear-encargo/E1-H5-elegir-la-documentacion-del-cliente.md`.
- Rango revisado: `c21b14c..9011582`. Los números de línea de este informe son los de
  `9011582`.
- Solo el grupo 3 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `9011582` | Verde: Ruff sin avisos, 500 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| Comparación de los 6 textos con la plantilla, con un script de un solo uso | Idénticos y en el mismo orden |
| `pytest` con 6 mutantes en un worktree temporal | Mueren 5; el otro es equivalente (ver «Mutantes») |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Descripciones que solo cambian en los espacios (Minor, dudoso)

El cargador compara las descripciones de forma exacta (`loader.py:234`), así que `"Planos"`
y `"Planos "` en un catálogo propio arrancan sin error, la página mostraría dos casillas con
el mismo texto y el encargo podría pedir las dos. Es el mismo criterio que siguen los
nombres cortos de los entregables (`loader.py:277`). Se acepta: solo pasa si el diseñador
edita así su catálogo, y las dos casillas se ven en la página.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Contar las vacías como repetidas | cargador | Sí | Muerto |
| Citar la última aparición y no la primera | cargador | Sí | Muerto |
| No informar de la repetida | cargador | Sí | Muerto |
| Numerar los tipos desde 0 | cargador | Sí | Muerto (5 tests) |
| Recortar antes de comprobar si está vacía | cargador | Sí | Equivalente |
| Una errata en una descripción | `catalogos.toml` de ejemplo | Sí | Muerto |

## Lo que resistió

- Los scenarios de `configuration` tienen su test, con el mensaje exacto.
- La repetida se acumula con los demás errores del fichero, y el mensaje está en castellano.
- Los 6 textos coinciden con la plantilla, carácter a carácter.
- El diff no tiene emails, IBAN ni firmas.
