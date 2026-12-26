# Revisión adversarial de E6-H2.T4 · El plazo de cambios al generar el contrato

- **Fecha:** 2026-12-26
- **Veredicto:** PASS (sin hallazgos Blocker ni Major)
- **Rango revisado:** `03bca2d..54de7fc`

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` (en `54de7fc`) | Verde: lint, formato, 1694 tests, cobertura del 99 %, prueba de humo y comprobaciones de la imagen |
| `./tests.sh` con cada mutante ejecutado, en un worktree temporal ya borrado | 4 muertos, 1 superviviente |

La revisión no ejecutó `./tests-browser.sh` ni repitió el recorrido a mano; los dos constan en la tarea 4.5.

## Hallazgos

### AR-1 · Ningún test fija el lugar de «Corrige el plazo de cambios.» entre varias correcciones (Minor, confirmado)

- **Evidencia:** en `contractmaker/ui/agreed_days.py`, cambiar el lugar `(2,)` de la corrección de `REVISION_DAYS` por
  `(0,)` deja en verde los 1694 tests. El plazo de realización sí tiene su test,
  `test_the_turnaround_to_correct_comes_after_the_start_date_and_the_hours`.
- **Escenario de fallo:** con varios datos no válidos en un encargo no urgente, un cambio futuro podría nombrar el
  plazo de cambios fuera del orden de la página sin que ningún test lo notara. El código actual es correcto.
- **Decisión:** aceptado sin test (usuario, 26/12/2026): solo afecta al orden de las frases del aviso.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| `<` por `<=` al comparar los dos plazos | Sí | Muerto |
| `contract_obstacles` comprueba el plazo también en un encargo urgente | Sí | Muerto |
| La corrección del plazo de cambios no sustituye al motivo nuevo | Sí | Muerto |
| La corrección del plazo de cambios nombra el de realización (AR-1 de T3) | Sí | Muerto |
| El lugar de la corrección, `(2,)` por `(0,)` | Sí | **Superviviente** (AR-1) |
| El motivo nuevo va antes que la documentación | No, razonado | Muerto |
| «1 días» en vez de «1 día» | No, razonado | Muerto |
| Los dos plazos del aviso intercambiados | No, razonado | Muerto |
| Quitar `is not None` | No, razonado | Muerto |
| El aviso usa `agreed_revision_days` en vez de `revision_days()` | No, razonado | Equivalente |

## Lo que resistió

- CA-9, CA-10 y CA-12 a CA-16, y el scenario del cambio de proyecto en una ventana atrasada, tienen un test que
  comprueba su `THEN`.
- Horas que crecen, campo oculto con un valor no válido (saliendo y sin salir de él), «PDF generado» y dos ventanas.
- El recorrido de la épica sigue el «Terminada cuando» del README de E6 (N-FUN-3).
- Sin `float` ni cálculos de importes nuevos, el dominio no importa la interfaz ni la persistencia, y el diff no trae
  firmas, IBAN ni emails.
- No hay ningún camino conocido que genere un contrato no urgente con menos días de cambios que de realización.
