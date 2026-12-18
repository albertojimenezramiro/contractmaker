# Revisión adversarial · e1-h2-job-list · E1-H2.T2

**Fecha:** 18/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 1 Major, 2 Minor)

Revisión del ticket E1-H2.T2 (grupo 2 de `tasks.md`). El Major y los dos Minor están
resueltos; la historia puede ir a pull request.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | La fila podría escribir «0,00 €» a mano y ningún test fallaría | Arreglado (f6ff993) |
| AR-2 | Minor | Confirmado | El test de la celda de estado no comprueba que el color esté enlazado | Arreglado (419ca44) |
| AR-3 | Minor | Confirmado | El test de la cabecera fija no comprueba `max-height` ni `top: 0` | Arreglado (60502b1) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible. No se descartó
ningún hallazgo.

## Alcance

- Rama `e1/e1-h2-job-list`; cambio `openspec/changes/e1-h2-job-list`; ticket E1-H2.T2 de
  `docs/backlog/E1-crear-encargo/E1-H2-ver-la-lista-de-encargos.md`.
- Rango revisado: `09faee2..f84c102`. Los números de línea de este informe son los de
  `f84c102`.
- Solo el grupo 2 de `tasks.md`; el grupo 1 tiene su propio informe.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `f84c102` | Verde: Ruff sin avisos, 310 tests, cobertura del 100 %, prueba de humo con 200 y 400 en HTTP y WebSocket, y la imagen de producción sin el catálogo |
| `pytest tests/ui` con 5 mutantes en un worktree temporal | Sobreviven 3 y mueren 2 (ver «Mutantes») |
| `git worktree list` al terminar | El worktree temporal está borrado |

Después de los arreglos, las comprobaciones de `tests.sh` (ejecutadas en local con sus
partes en paralelo) pasan con la prueba de humo, y cada mutante superviviente hace fallar
su test.

## Hallazgos

### AR-1 · El importe de la fila podía ser un texto fijo (Major, confirmado)

`job_row` (`contractmaker/ui/job_list.py:35`) escribe `format_amount(job_total(job))`,
pero el único total posible es 0,00 €: cambiarlo por el texto «0,00 €» dejaba los tests en
verde, y en E2 la lista mostraría 0,00 € en encargos con importe. El diseño (decisión 1)
descartó ese texto precisamente por eso. Un test nuevo da a la fila un total de 1234,56.

### AR-2 · El color de la celda podía quedarse sin enlazar (Minor, confirmado)

Sin los dos puntos de `:color`, Vue toma la expresión como nombre de un color y los
estados salen sin el suyo. El test comprueba ahora la expresión completa.

### AR-3 · La cabecera fija podía perder sus condiciones (Minor, confirmado)

Sin `max-height` la tabla no tiene desplazamiento propio y la cabecera se va con la
página. El test del tema comprueba ahora `max-height` y `top: 0`. Que se vea fija sigue
siendo una comprobación a mano (tarea 2.7).

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `format_amount(job_total(job))` → `"0,00 €"` | `ui/job_list.py:35` | Sí | **Superviviente** (AR-1); muerto tras f6ff993 |
| `:color=` → `color=` en la celda del estado | `ui/base.py:29` | Sí | **Superviviente** (AR-2); muerto tras 419ca44 |
| Sin `max-height: 70vh` | `ui/theme.py:24` | Sí | **Superviviente** (AR-3); muerto tras 60502b1 |
| El aviso de lista vacía no se oculta | `ui/job_list.py` | Sí | Muerto (CA-4) |
| La tabla vacía no se oculta | `ui/job_list.py` | Sí | Muerto (CA-3) |
| `STATUS_COLORS` intercambiados | `ui/base.py` | No, razonado | Muerto |
| `Amount` sin negrita | `ui/base.py` | No, razonado | Muerto |
| `text-muted` al revés en el último PDF | `ui/job_list.py` | No, razonado | Muerto |
| `is None` → `is not None` en el último PDF | `ui/job_list.py` | No, razonado | Muerto |
| Sin `wrap-cells` o sin `sticky-header` | `ui/job_list.py` | No, razonado | Muerto |
| La lista no se lee al construirla | `ui/job_list.py` | No, razonado | Muerto |
| El tema no añade su CSS | `ui/theme.py` | No, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de la lista (`jobs`) tiene un test que comprueba su `THEN`; no hay
  comportamiento fuera de las specs.
- Dinero: sin `float` ni redondeos nuevos; la interfaz solo llama a `job_total` y
  `format_amount`, del dominio.
- Capas (ADR-0003): el diff no toca el dominio, y la interfaz depende de él y no al revés.
- Colores (ADR-0017, C-UI-4): el único literal nuevo está en `theme.py`.
- Las fechas y los importes usan los formatos del dominio (RNF-10); los textos visibles
  están en castellano y el código en inglés.
- Sin cambios en persistencia, transiciones, red ni ficheros; el filtro de `Host` sigue
  pasando la prueba de humo.
- CA-7 se prueba con dos usuarios.
- Cada test nuevo cita su RF, RNF o ADR, y las funciones nuevas están anotadas.
- El diff no tiene emails, IBAN ni firmas.
- El texto de las celdas lo escapa Vue.
