# Revisión adversarial · I1-T1 · 21/12/2026

**Veredicto: PASS WITH GAPS.** Ningún Blocker y dos Major, resueltos los dos con el usuario
(AR-1 y AR-2). Se puede archivar.

**Rango revisado:** `73c6bf2..0935d68` (18 commits, todos con el ámbito `I1-T1`). El
revisor no conocía la conversación. El diff no toca `contractmaker/` ni `main.py`, así que
los mutantes se hicieron sobre el código de entorno y las fixtures, y sobre la aplicación
para ver si los tests de navegador los matan.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | verde, 520 tests, 100 %, y los dos pasos de la imagen de producción |
| `./tests-browser.sh` | verde, 4 tests en 10,4 s |
| Reloj de la aplicación en el 2/1/2027 y el test del navegador en inglés | **falla**: `KeyError: ContractNumber(year=2026, sequence=25)` |
| `console.error` en la página de inicio y el mismo test | `1 passed, 1 error`: `['boom from the page'] == []` |

El disco se llenó durante la revisión y los mutantes que quedaban se razonaron sin ejecutar.

## Hallazgos

| Id | Severidad | Clasificación | Qué | Resolución |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | El test del navegador en inglés fijaba `ContractNumber(2026, …)` y la aplicación numera con el año de su reloj: desde el 1/1/2027 el test y el trabajo `browser` saldrían en rojo sin fallo real | Corregido: lee el número completo de la URL. Comprobado con el reloj de la aplicación en 2027 (`25a90e0`) |
| AR-2 | Major | Confirmado en parte | Ningún test protegía el `assert errors == []` de la fixture de la consola: quitarlo dejaba los 4 tests en verde. «Datos aislados» y «Fallo de un test» no tienen test | Se quitaron de la spec esos dos scenarios, que prueban a pytest y no código nuestro; se añadió el test de la fixture con `pytester`, que muere sin el `assert` (tarea 1.14, `c26e417`) |
| AR-3 | Minor | Confirmado | `tests.sh` solo buscaba el paquete de Python, no `/ms-playwright`, y la spec dice «ni su navegador» | Nuevo paso con `test ! -e /ms-playwright` y su mutante (tarea 1.15, `846b440`) |
| AR-4 | Minor | Confirmado | Un error de consola sale como `ERROR` del cierre del test y no como `FAILED`, y la spec decía «falla» | La spec dice «falla o termina con error al cerrarse» (`ad66b6e`) |
| AR-5 | Minor | Confirmado | El ticket y `tasks.md` no coincidían: un criterio con evidencia sin marcar, una coma doble y un estado «hecho» que aún no cabía | Corregido (`e73e32a`) |
| AR-6 | Minor | Dudoso | El test del doble clic espera 120 ms entre clics y 600 ms al final: en una máquina lenta podría quedar en verde sin discriminar | Sin cambios. Depende de la velocidad de GitHub Actions, que aún no se ha medido; lo cubre el criterio de ADR-0021 sobre tests inestables |

## Mutantes

| Mutante | Dónde | Estado |
|---|---|---|
| Reloj de la aplicación en 2027 | `main.py` | ejecutado: mató al test, por AR-1 (ya corregido) |
| `console.error` en la página de inicio | `contractmaker/app.py` | ejecutado: muerto (error en el cierre) |
| Quitar `assert errors == []` | `tests/browser/conftest.py` | razonado: sobrevivía (AR-2); tras la tarea 1.14, **ejecutado y muerto** |
| `data_dir` con alcance de sesión | `tests/browser/conftest.py` | razonado: probablemente muerto por el alta duplicada de 20260031 |
| `is not None` por `is None` en la comprobación de Playwright | `tests.sh` | razonado: muerto, el propio paso falla |
| Quitar `--ignore=tests/browser` | `pyproject.toml` | razonado y ya visto en la tarea 1.2: la recogida falla |
| `VIEWPORT` a 1920 de ancho | `tests/browser/conftest.py` | razonado: muerto por la comprobación de 1366 × 768 |
| Quitar `set -eu` | `tests-browser.sh` | razonado: equivalente |
| `/ms-playwright` en la etapa `base` | `Dockerfile` | ejecutado después (tarea 1.15): muerto |

## Descartados

Ninguno.

## Lo que resistió

- `./tests.sh` y la exclusión: 520 tests y el 100 %; `tests/browser` no se recoge y la
  imagen de test no lleva Playwright.
- Imagen de producción: la etapa `browser` cuelga de `test`, `production` cuelga de `base`
  y sigue la última; el paso nuevo falla también si `docker run` no se pudo ejecutar.
- Integración continua: dos trabajos sin `needs`, los dos con `timeout-minutes: 15` y
  `permissions: contents: read`.
- Acceso local (RNF-8): `serve.py` escucha en 127.0.0.1 y pasa por el mismo `setup` con el
  filtro de `Host`.
- Dinero, durabilidad y bloqueo (RF-40): el diff no toca `contractmaker/` ni `main.py`.
- Reglas del proyecto: los tests citan RF-9, RNF-9, RNF-10 y RF-12, y el test de citas
  recorre `tests/browser`; código y comentarios en inglés; sin firmas, IBAN ni emails.
- Documentación (C-ENT-3): la §1.4 del README y «Comandos» de `CLAUDE.md` describen
  `./tests-browser.sh` como funciona.
