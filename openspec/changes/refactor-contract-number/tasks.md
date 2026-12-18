# Tasks

Cada tarea es un commit (Conventional Commits en inglés, sin ámbito porque el cambio no
sale de un ticket; `design.md`, D7) que deja `./tests.sh` en verde. Los tests se escriben
antes que el código y se ve que fallan. El cambio va en la rama `refactor/contract-number`,
con un pull request al terminar, con el cambio ya archivado. La tarea de verificación del
final no produce commit salvo que cambie ficheros.

## 1. ContractNumber

- [ ] 1.1 Crear `contractmaker/domain/contract_number.py` con `ContractNumber` (D1 a D4):
  `year`, `sequence`, `following(last, year)`, `from_int`, `int()` y `str()`, y
  `FIRST_SEQUENCE_NUMBER`. Tests en `tests/domain/test_contract_number.py` (RF-2):
  `following(None, 2026)` es `ContractNumber(2026, 25)`; los casos de
  `test_next_contract_number` con los mismos valores (20260025 → 20260026 en 2026,
  20260026 → 20270027 en 2027, 20260031 → 20260032, 20260032 → 20270033), todavía sin
  borrar el test viejo; `from_int(20260025)` da `ContractNumber(2026, 25)` e `int()` lo
  devuelve a 20260025; `str()` da «20260025»; `ContractNumber(2026, 25) <
  ContractNumber(2027, 1)`; un año fuera de 1000–9999, un correlativo 0 o 10000 y
  `following` detrás del 9999 se rechazan con `ValueError`. Nadie usa todavía el objeto.
  Se verifica con `./tests.sh` en verde.
- [ ] 1.2 `OpenJobs.create` calcula el número con `ContractNumber.following` (convirtiendo
  el último con `from_int` y el resultado con `int()` mientras `Job` siga con enteros) y
  se quitan `next_contract_number` y `FIRST_SEQUENCE_NUMBER` de `calculation.py`, con
  `test_next_contract_number`, cuyos casos ya están en 1.1 (D2). Los tests de
  `tests/integration/test_open_jobs.py` siguen pasando sin cambios. Se verifica con
  `./tests.sh` en verde.

## 2. El número de contrato es un ContractNumber

- [ ] 2.1 `Job.contract_number`, los parámetros y resultados de `JobRepository`, de los
  dos repositorios y de `OpenJobs` pasan a ser `ContractNumber` (D4). Los repositorios
  convierten al escribir y al leer; el de memoria ordena por `sequence`; el de SQLite
  conserva `% 10000` con un comentario que remite a `ContractNumber` (D5). `JobList` pone
  `int(job.contract_number)` en la fila y `NewJobForm` escribe el número con `str()`.
  `dev/component_catalog.py` construye sus encargos con el nuevo tipo. Las aserciones de
  los tests cambian solo la forma del valor esperado, con el mismo número (D6). Se
  verifica con `./tests.sh` en verde y con `grep -rn "10_000\|10000" contractmaker`, que
  solo encuentra el SQL de SQLite.

## 3. Convenciones

- [ ] 3.1 Añadir a «Ramas» de `CLAUDE.md` el tipo `refactor/`, para una refactorización
  fuera del backlog, y a «En código» de Encargo, en `docs/glossary.md`, que el número de
  contrato es de tipo `ContractNumber` (DoD P-6), con el texto aprobado por el usuario:
  «**En código:** `Job`, `jobs`; el proyecto es `project_name` y el número de contrato,
  `contract_number`, de tipo `ContractNumber`». Se verifica leyendo el diff.

## 4. Verificación

- [ ] 4.1 Verificar DoD P-1 a P-6, N-REF-1 (con la excepción de D6), N-REF-2, C-DOM-1 a
  C-DOM-3, C-APP-1, C-APP-2, C-DAT-1, C-DAT-2 y C-UI-1 a C-UI-6, y a mano con
  `./start.sh`: crear un encargo y ver su número en el aviso y en la lista, igual que
  antes del cambio. Anotar el resultado en las notas de esta tarea.

## Workflow follow-up

- `/openspec-verify-change` y `/adversarial-review` sobre los commits de la rama; la
  revisión comprueba que cada aserción cambiada conserva su número (D6).
- `/openspec-archive-change` y el pull request de la rama.
