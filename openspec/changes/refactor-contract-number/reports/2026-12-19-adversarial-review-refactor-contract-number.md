# Revisión adversarial · refactor-contract-number

**Fecha:** 19/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del cambio entero, que no sale de ningún ticket. El Minor está resuelto.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | `design.md` decía que un número inválido en la base de datos solo impedía leer ese encargo; impide listarlos todos | Riesgo corregido (0c963a3); el código no cambia |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible. No se descartó
ningún hallazgo.

## Alcance

- Rama `refactor/contract-number`; cambio `openspec/changes/refactor-contract-number`; sin
  ticket.
- Rango revisado: `7dfd5a8..4da2d67`. Los números de línea de este informe son los de
  `4da2d67`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `4da2d67` | Verde: Ruff sin avisos, 322 tests, cobertura del 100 %, prueba de humo con 200 y 400 en HTTP y WebSocket, catálogo de estados fuera de la imagen |
| Búsqueda de emails e IBAN en el diff | Sin coincidencias |
| `grep -rn "10_000\|10000" contractmaker` | Solo el SQL de `sqlite_repository.py:127` |
| Seis mutantes en un worktree temporal, con `./tests.sh` | Ver «Mutantes» |
| `list_jobs` de SQLite con las filas 20260025 y 20270000 | `ValueError` para toda la lista (AR-1) |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Una fila con un número inválido impide listar todos los encargos (Minor, confirmado)

`sqlite_repository.py:122` convierte cada fila con `ContractNumber.from_int`, así que una
sola fila que el objeto rechace, como un 20270000, hace fallar `list_jobs` y con él la
página de inicio. `design.md` decía que fallaría «leer ese encargo». Aparte, al crear un
encargo detrás del correlativo 9999, `NewJobForm` no captura el `ValueError` y el
diseñador no ve ningún aviso. A ninguno de los dos casos se llega en la práctica: D3 lo
acepta, y los riesgos de `design.md` describen ahora los dos.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| El repositorio en memoria ordena por el número y no por `sequence` | `memory_repository.py:33` | Sí | Muerto |
| `ORDER BY` sin `% 10000` | `sqlite_repository.py:127` | Sí | Muerto |
| `following` conserva el año de `last` | `contract_number.py:31` | Sí | Muerto |
| `0 < sequence` → `0 <= sequence` | `contract_number.py:22` | Sí | Muerto |
| La fila de `JobList` lleva el objeto y no el entero | `job_list.py:40` | Sí | Muerto |
| `year < _YEAR_SHIFT` → `year <= _YEAR_SHIFT` | `contract_number.py:20` | Sí | Muerto |
| Sin `order=True` | `contract_number.py:12` | No, razonado | Muerto |
| `__str__` → `repr` | `contract_number.py:41` | No, razonado | Muerto |
| `get` de SQLite sin `int()` | `sqlite_repository.py:115` | No, razonado | Muerto |
| `divmod` con otro divisor para el correlativo | `contract_number.py:36` | No, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Cada punto de `proposal.md` y de D1 a D5 tiene su código.
- D6: cada aserción cambiada conserva su número y no se quitó ninguna; los cinco casos de
  `test_next_contract_number` están en `test_contract_number.py`.
- El cambio no toca horas, tarifas ni importes.
- El esquema no cambia, y el cambio confirmado sigue sobreviviendo a una parada forzada.
- El número es inmutable y sin setter: el bloqueo del encargo (RF-40) no cambia.
- Las claves de `OpenJobs` son iguales vengan de `following` o de `from_int`, así que las
  pestañas siguen compartiendo el encargo.
- El año sigue saliendo del reloj inyectado, en hora de España.
- El aviso y la tabla muestran el número igual que antes (RNF-10).
- El dominio solo importa del dominio, el código está en inglés y anotado, y cada test
  cita su RF.
- El diff no tiene emails, IBAN ni firmas.
