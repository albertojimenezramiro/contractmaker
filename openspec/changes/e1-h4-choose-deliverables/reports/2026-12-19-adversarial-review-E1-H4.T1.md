# Revisión adversarial · e1-h4-choose-deliverables · E1-H4.T1

**Fecha:** 19/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 2 Minor)

Revisión del ticket E1-H4.T1 (grupo 1 de `tasks.md`). El usuario aceptó las propuestas de
los dos hallazgos el 19/12/2026.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | No está decidido cómo se carga un encargo con «PDF generado» y entregables | Decidido en `design.md` (decisión 1); el código y su test van en la tarea 2.3 |
| AR-2 | Minor | Confirmado | Ninguna spec ni test dice cuánto suma un encargo con entregables sin órdenes | Corregido: delta de `calculations` y tarea 1.4 (`968725e`) |

**Clasificación:** «Confirmado», la evidencia es real y el escenario de fallo es plausible.
No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h4-choose-deliverables`; cambio `openspec/changes/e1-h4-choose-deliverables`;
  ticket E1-H4.T1 de `docs/backlog/E1-crear-encargo/E1-H4-elegir-los-entregables.md`.
- Rango revisado: `01de102..749199f`. Los números de línea de este informe son los de
  `749199f`.
- Solo el grupo 1 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `749199f` | Verde: Ruff sin avisos, 388 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| `pytest` con 6 mutantes en un worktree temporal | Mueren los 6 (ver «Mutantes») |
| `Job(..., status=PDF_GENERATED).add_deliverable(...)` | `JobLockedError` (AR-1) |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Cargar un encargo bloqueado con sus entregables (Minor, confirmado)

`Job.__init__` acepta el estado pero no los entregables, y la única entrada es
`add_deliverable`, que rechaza un encargo con «PDF generado», pide un tipo del catálogo y
crea el entregable sin nota. Los dos repositorios construyen el encargo con su estado ya
puesto. Hoy no se alcanza, porque no se guardan entregables; en E1-H4.T2, leer un encargo
bloqueado con entregables habría fallado, y con él la lista entera. Se decidió que `Job` los
reciba en su constructor, y `Deliverable`, su nota.

### AR-2 · El total de un encargo con entregables (Minor, confirmado)

La spec `calculations` fijaba 0,00 € solo «mientras un encargo no tenga entregables», y el
docstring de `tests/ui/test_job_list.py:483` decía lo mismo. Desde este ticket puede
tenerlos, y el total sigue en 0,00 € hasta que E2 traiga las órdenes de trabajo. Se amplió
el requisito, con su scenario y su test, y se corrigió el docstring.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Comparar `Deliverable` por nombre y nota, no por identidad | `Deliverable` | Sí | Muerto (3 tests) |
| Quitar `_check_unlocked()` al anotar | `set_deliverable_note` | Sí | Muerto (1 test) |
| `>` por `>=` en el límite de 140 | `_set_note` | Sí | Muerto (1 test) |
| Quitar el `strip()` de la nota | `_set_note` | Sí | Muerto (3 tests) |
| Quitar `_check_contains` al anotar | `set_deliverable_note` | Sí | Muerto (1 test) |
| Insertar al principio en vez de al final | `add_deliverable` | Sí | Muerto (6 tests) |
| Quitar `_check_unlocked()` al añadir o al quitar | `add_deliverable`, `remove_deliverable` | No | Muerto, razonado |
| Quitar `_check_contains` al quitar | `remove_deliverable` | No | Muerto, razonado |
| Intercambiar `short_name` y `description` | `add_deliverable` | No | Muerto, razonado |
| Guardar la nota antes de validar su longitud | `_set_note` | No | Muerto, razonado |

## Lo que resistió

- Dos entregables iguales no se confunden: se quita el primero, el del medio y el último, y
  los que quedan no se tocan.
- El bloqueo con «PDF generado» rechaza añadir, anotar y quitar sin cambiar nada, y ni la
  lista ni los atributos se pueden asignar desde fuera.
- El límite de la nota: 140 caracteres con espacios alrededor se aceptan, 141 se rechazan y
  la nota anterior se conserva.
- Los textos se copian del catálogo, sin guardar una referencia al tipo.
- Con dos pestañas, la identidad basta: `OpenJobs` no descarta instancias.
- El diff no añade cantidades, redondeos ni fechas, y no toca la persistencia, el `Host` ni
  la configuración.
- La condición propia del ticket: la nota de RF-41 está en el README de E2.
