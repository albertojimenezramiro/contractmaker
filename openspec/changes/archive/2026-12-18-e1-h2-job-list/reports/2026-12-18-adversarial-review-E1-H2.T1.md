# Revisión adversarial · e1-h2-job-list · E1-H2.T1

**Fecha:** 18/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 1 Major, 3 Minor)

Revisión del ticket E1-H2.T1 (grupo 1 de `tasks.md`). El Major y los tres Minor están
resueltos.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | El rechazo de una fracción de céntimo solo se prueba con un valor que redondea hacia arriba | Arreglado (694eec6) |
| AR-2 | Minor | Confirmado | El test de «Un encargo nuevo no tiene PDF» no pasa por `OpenJobs.create` | Arreglado (a838835) |
| AR-3 | Minor | Dudoso | La nota de E3 describe mal cómo se notaría no guardar la fecha del último PDF | Nota corregida (4a96f48) |
| AR-4 | Minor | Dudoso | `format_amount` escribe «-0,00 €» y, con un importe no finito, no lanza `ValueError` | Aplazado a E2, anotado en su README (1d4bce2); el código no cambia |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible; «Dudoso», la
evidencia es real, pero el fallo depende de algo que no está escrito en el cambio de
OpenSpec, el PRD o un ADR. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h2-job-list`; cambio `openspec/changes/e1-h2-job-list`; ticket E1-H2.T1 de
  `docs/backlog/E1-crear-encargo/E1-H2-ver-la-lista-de-encargos.md`.
- Rango revisado: `f2b2e8f..eec064c`. Los números de línea de este informe son los de
  `eec064c`.
- Solo el grupo 1 de `tasks.md`; el grupo de E1-H2.T2 queda fuera.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `eec064c` | Verde: Ruff sin avisos, 288 tests, cobertura del 100 %, prueba de humo con 200 y 400 en HTTP y WebSocket |
| Mutantes en un worktree temporal, con `./tests.sh` completo | Ver «Mutantes» |
| `format_amount(Decimal("0.674"))` con el mutante de AR-1 | Devuelve «0,67 €» sin error |
| `format_amount` sin mutar con `-0.00`, `1E+30` e `Infinity` | «-0,00 €» para el primero; `InvalidOperation` para los otros dos |
| `git worktree list` al terminar | El worktree temporal está borrado |

Después de los arreglos, las comprobaciones de `tests.sh` (ejecutadas en local con sus
partes en paralelo) pasan con 290 tests y la prueba de humo.

## Hallazgos

### AR-1 · El rechazo de una fracción de céntimo solo se prueba hacia arriba (Major, confirmado)

`contractmaker/domain/formats.py:48` compara `value != round_to_cent(value)`, y el único
test de rechazo usaba `0.675`, que redondea a 0,68. Con `<` en lugar de `!=`, la suite
seguía en verde y `0.674` salía como «0,67 €»: un cálculo de E2 que se saltara el redondeo
llegaría al contrato sin que fallara nada. El test prueba ahora también `0.674`, y con ese
mutante falla.

### AR-2 · La creación de un encargo no estaba probada (Minor, confirmado)

El scenario habla de crear un encargo, y el test solo construía un `Job`. Si
`OpenJobs.create` le pusiera una fecha, nada fallaría. Hay un test nuevo en
`tests/integration/test_open_jobs.py`, que falla con un `create` que la ponga.

### AR-3 · La nota de E3 apuntaba a otro síntoma (Minor, dudoso)

La nota decía que, sin guardar la fecha, la lista seguiría mostrando «sin generar».
`OpenJobs.list_jobs` devuelve las instancias abiertas, así que la fecha se vería hasta
reiniciar la herramienta. La nota pide ahora comprobarla con un repositorio nuevo sobre la
misma base de datos.

### AR-4 · Casos límite de `format_amount` sin decidir (Minor, dudoso)

La spec no dice nada de un -0 ni de un importe no finito o demasiado grande. En E1-H2 no
se puede llegar a ellos, porque el único total es 0,00 €. Queda en «Pendiente de E1-H2»
del README de E2.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `!=` → `<` en la comprobación de céntimos | `formats.py:48` | Sí | **Superviviente** (AR-1); muerto tras 694eec6 |
| Comprobación limitada a `value < 0` | `formats.py:48` | Sí | Muerto |
| Comprobación quitada (`if False:`) | `formats.py:48` | Sí | Muerto, pero solo por Ruff (el `import` queda sin uso) |
| Separadores `maketrans(",", ".")` | `formats.py:12` | Sí | Muerto |
| `job_total` devuelve `Decimal(0)` sin `round_to_cent` | `calculation.py:45` | Sí | Muerto |
| `_copy` del repositorio en memoria conserva `last_pdf_date` | `memory_repository.py:8` | Sí | Muerto |
| Sin « €», o sin separador de miles | `formats.py:51` | No, razonado | Muerto |
| `Job` no guarda o no devuelve `last_pdf_date` | `job.py:45`, `job.py:70` | No, razonado | Muerto |
| SQLite conserva la fecha | `sqlite_repository.py` | No, razonado | Equivalente (no hay columna) |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de las specs de `calculations` y de «Fecha del último PDF» tienen su test.
- Dinero (ADR-0012): sin `float`; el único redondeo es `round_to_cent`, y `format_amount`
  solo lo usa para comparar.
- Capas (ADR-0003): las dependencias nuevas son de dominio a dominio y no forman ciclos.
- El dominio no lee el reloj para la fecha del último PDF.
- El atributo nuevo es de solo lectura: el bloqueo del encargo (RF-40) no cambia.
- El código está en inglés y anotado, y cada test cita su RF, RNF o ADR.
- El diff no tiene emails, IBAN ni firmas.
