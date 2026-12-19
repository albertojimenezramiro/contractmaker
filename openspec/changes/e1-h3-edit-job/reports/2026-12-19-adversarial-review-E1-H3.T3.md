# Revisión adversarial · e1-h3-edit-job · E1-H3.T3

**Fecha:** 19/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 1 Major, 1 Minor)

Revisión del ticket E1-H3.T3 (grupo 3 de `tasks.md`). El Major y el Minor están resueltos;
la historia puede ir a pull request.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | La fecha recordada podría no actualizarse al guardar y ningún test fallaría | Arreglado (84f7888) |
| AR-2 | Minor | Confirmado | Una fecha no válida podría guardar sin nada pendiente y ningún test fallaría | Arreglado (88fc233) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible. No se descartó
ningún hallazgo.

## Alcance

- Rama `e1/e1-h3-edit-job`; cambio `openspec/changes/e1-h3-edit-job`; ticket E1-H3.T3 de
  `docs/backlog/E1-crear-encargo/E1-H3-completar-los-datos-del-encargo.md`.
- Rango revisado: `eb4eb1a..e4424f7`. Los números de línea de este informe son los de
  `e4424f7`.
- Solo el grupo 3 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `e4424f7` | Verde: Ruff sin avisos, 366 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| 7 mutantes en un worktree temporal (`ruff check` y `pytest tests/ui`) | Mueren 4, sobreviven 2 y 1 es equivalente (ver «Mutantes») |
| AR-1 y AR-2 repetidos con la suite completa | Los dos sobreviven con 366 tests en verde |
| `git worktree list` al terminar | El worktree temporal está borrado |

Después de los arreglos, las comprobaciones de `tests.sh` (ejecutadas en local con sus
partes en paralelo) pasan, con 367 tests, y cada mutante superviviente hace fallar su test.

## Hallazgos

### AR-1 · La fecha recordada podía quedarse sin actualizar (Major, confirmado)

`JobDataForm` recuerda la fecha que mostraba el campo para saber si se ha cambiado en esa
página (`contractmaker/ui/job_data_form.py:88`). Sin actualizarla al guardar, volver a la
fecha de antes no se guardaba, y una pestaña podía deshacer la fecha puesta en otra. El
código lo hacía bien, pero ningún test lo protegía. Un test nuevo cambia la fecha, escribe
otra vez la anterior y la lee del disco.

### AR-2 · Una fecha no válida podía guardar sin nada pendiente (Minor, confirmado)

Con una fecha no válida solo se reintenta un guardado pendiente
(`contractmaker/ui/job_data_form.py:81`). Guardar siempre habría escrito de más y, sin
permiso de escritura, avisado de un cambio que no existe. El test que cuenta los guardados
sale ahora también del campo de la fecha con «31/02/2027».

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| No actualizar la fecha recordada después de guardar | `ui/job_data_form.py:88` | Sí | **Superviviente** (AR-1); muerto tras 84f7888 |
| `_save()` en vez de `_retry()` con una fecha no válida | `ui/job_data_form.py:81` | Sí | **Superviviente** (AR-2); muerto tras 88fc233 |
| Sin `_retry()` con una fecha no válida | `ui/job_data_form.py:81` | Sí | Muerto |
| Sin comparar la fecha con la recordada | `ui/job_data_form.py:84` | Sí | Muerto |
| El calendario no confirma el campo | `ui/base.py:84` | Sí | Muerto |
| `text` sin `or ""`, con el `null` del calendario | `ui/base.py:90` | Sí | Muerto |
| Sin `hide_error()` | `ui/job_data_form.py:83` | Sí | Equivalente: NiceGUI quita el error al cambiar el valor |
| La fecha escrita con otro formato | `ui/job_data_form.py:22` | No, razonado | Muerto |
| La fecha recordada vacía al abrir | `ui/job_data_form.py:53` | No, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de «Cambiar la fecha de comienzo de un encargo» tiene un test que comprueba
  su `THEN`, la mayoría leyendo el disco.
- El calendario confirma después de su propio manejador, así que ve ya el día elegido.
- Una fecha no válida no llega al encargo cuando se guarda otro dato.
- El bloqueo del encargo (RF-40): el camino nuevo pasa por `Job.set_start_date`.
- Fechas: ningún código nuevo calcula «hoy»; el formato lo pone el dominio.
- Sin cambios en dinero, configuración, ficheros ni el filtro de `Host`.
- Capas, tipos, idiomas, citas en los tests, catálogo y guía.
- El diff no tiene emails, IBAN ni firmas.
