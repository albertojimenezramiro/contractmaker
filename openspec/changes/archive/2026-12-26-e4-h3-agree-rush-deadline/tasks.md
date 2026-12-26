# Tasks

## 1. E4-H3.T1 · El plazo de realización acordado

- [x] 1.1 Añadir a `Job` `agreed_turnaround_days`, `set_agreed_turnaround_days()`, `JobNotRushError` e
  `InvalidDaysError`, y hacer que `turnaround_days()` devuelva el acordado solo en un urgente (design, decisión
  1). Tests en `tests/domain/test_job.py` con los scenarios de «Plazo de realización acordado», incluidos los 5
  y 10 días al desmarcar. Añadir al glosario «Plazo acordado», en «Plazo de realización».
- [x] 1.2 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1, C-DOM-2 y C-DOM-3.
  - `./tests.sh`, en verde (25/12/2026): 1408 tests, cobertura del 99 %, lint, formato y prueba de humo.
  - La verificación del grupo no encontró nada crítico ni avisos.
  - DoD: P-2 a P-6 y C-DOM-1 a C-DOM-3 cumplen. N-FUN-1 no tiene criterios que mirar, porque el ticket no cierra
    ninguno. N-FUN-2 se hace al terminar la historia. P-1 se mira en la integración continua tras el push. La
    revisión adversarial está en `reports/2026-12-25-adversarial-review-E4-H3.T1.md`.

## 2. E4-H3.T2 · Guardar el plazo acordado

- [x] 2.1 Añadir la migración 8 (design, decisión 2) y pasar a 8 la versión que esperan los tests. Test en
  `tests/integration/test_migrations.py` con el scenario «Base de datos anterior al plazo acordado», con su
  copia previa.
- [x] 2.2 Guardar y leer el plazo acordado en `SqliteJobRepository` y copiarlo en `InMemoryJobRepository`. Tests
  en `tests/integration/test_job_repository.py`, con los dos repositorios, de ponerlo, quitarlo y conservarlo en
  un encargo desmarcado.
- [x] 2.3 Test en `tests/integration/test_durability.py` con el scenario «Cierre forzado después de acordar el
  plazo».
- [x] 2.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DAT-1 y C-DAT-2.
  - `./tests.sh`, en verde (25/12/2026): 1428 tests, cobertura del 99 %, lint, formato y prueba de humo.
  - La verificación del grupo no encontró nada crítico ni avisos.
  - El fixture de E4-H1 que simula una base de datos anterior a la urgencia (`tests/ui/test_rush_mark.py`)
    quita ahora también la columna nueva.
  - DoD: P-2 a P-6, C-DAT-1 y C-DAT-2 cumplen. N-FUN-1 no tiene criterios que mirar, porque el ticket no cierra
    ninguno. N-FUN-2 se hace al terminar la historia. P-1 se mira en la integración continua tras el push. La
    revisión adversarial está en `reports/2026-12-25-adversarial-review-E4-H3.T2.md`.

## 3. E4-H3.T3 · Poner el plazo acordado en la página

- [x] 3.1 Añadir `parse_days()` a `domain/formats.py` (design, decisión 3), con sus tests en
  `tests/domain/test_formats.py`.
- [x] 3.2 Añadir `DaysField` a `ui/base.py`, con sus estados en el catálogo, su fila en la guía de interfaz (§4)
  y tests en `tests/ui/test_base.py`.
- [x] 3.3 Añadir `AgreedTurnaroundField` y ponerlo en `JobDeadlines` (design, decisión 3), apuntado en
  `JobSaver.on_save` y en `JobSaver.fields`, con sus estados en el catálogo y, en la guía, su fila y el patrón
  de §5. Tests en `tests/ui/test_job_deadlines.py` con los scenarios de `estimates` de «Plazo de realización
  acordado en la página» y el de «El total de horas y los plazos solo se leen».
- [x] 3.4 Tests en `tests/ui` con los scenarios de `contracts` de «El contrato lleva el plazo acordado», y de
  `jobs` «Si no se puede guardar el plazo acordado, se avisa» y «El plazo acordado se conserva aunque la
  herramienta se cierre de golpe».
- [x] 3.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6 y la condición propia (el patrón en la
  guía de interfaz). A mano, con `./start.sh` y Chrome a 1366 × 768: CA-1 a CA-8, CA-11 y CA-12, y entrar y
  salir del campo sin escribir.
  - `./tests.sh` (1475 tests, lint, formato y prueba de humo) y `./tests-browser.sh` (28 tests), en verde
    (26/12/2026).
  - A mano (26/12/2026), la herramienta arrancada con `./start.sh`, configuración de ejemplo, Google Chrome 156 sin
    interfaz a 1366 × 768, manejado por el agente: CA-1 a CA-8, CA-11 y CA-12 cumplen, con las cifras de los
    criterios, y entrar y salir del campo vacío no acuerda nada. CA-8, leyendo los PDF; CA-11, matando el
    contenedor; CA-12, quitando el permiso de escritura al directorio de datos. Sin errores de consola ni
    desplazamiento horizontal.
  - Con `./components.sh`, los estados de `DaysField`, `AgreedTurnaroundField` y `JobDeadlines`: la lista de la
    guía (§7) cumple.
  - El campo de un encargo con «PDF generado» ya es de solo lectura, con su estado en el catálogo, adelantado de
    la tarea 4.2: un test existente de RF-40 exige que ningún campo de esa página admita escritura. Los scenarios
    del plazo con «PDF generado» siguen en la 4.2.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6 y la condición propia cumplen. P-1 se mira en la
    integración continua tras el push, y P-3 con la revisión adversarial.

## 4. E4-H3.T4 · El plazo al generar, con el PDF generado y con dos ventanas

- [x] 4.1 Dar a `PageFields` la corrección del campo (design, decisión 3). Tests en
  `tests/ui/test_contract_generation.py` con los scenarios de «Un plazo acordado no válido impide generar
  mientras el encargo es urgente», también desmarcando la urgencia sin salir antes del campo.
- [x] 4.2 Tests con los scenarios de `jobs` «El plazo acordado de un encargo con “PDF generado”», el segundo con dos
  ventanas. El campo ya es de solo lectura desde E4-H3.T3.
- [x] 4.3 Test con dos ventanas del scenario «Un cambio de proyecto en una ventana atrasada conserva el plazo».
- [x] 4.4 Comprobar que E4-H2.T1 está en `main` y traer `main` a la rama con un merge; si no lo está, parar. Se
  verifica con `./tests.sh` en verde tras el merge.
- [x] 4.5 Añadir `tests/ui/test_e4_journey.py`, que recorre el «Terminada cuando» del README de E4 (N-FUN-3).
- [x] 4.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, N-FUN-3 y C-UI-1 a C-UI-6. A mano, con `./start.sh` y
  Chrome a 1366 × 768: CA-9, CA-10 y CA-13 a CA-15.
  - `./tests.sh` (1533 tests, lint, formato y prueba de humo) y `./tests-browser.sh` (28 tests), en verde
    (26/12/2026).
  - A mano (26/12/2026), la herramienta arrancada con `./start.sh`, configuración de ejemplo, Google Chrome 156 sin
    interfaz a 1366 × 768, manejado por el agente: CA-9, CA-10 y CA-13 a CA-15 cumplen. CA-9, con el `0` sin
    salir del campo y después de salir. CA-8, CA-10, CA-14 y CA-15, leyendo los PDF. Sin errores de consola ni
    desplazamiento horizontal.
  - DoD: P-2, P-4 a P-6, N-FUN-1 a N-FUN-3 y C-UI-1 a C-UI-5 cumplen. C-UI-6 no tiene estados nuevos ni
    cambiados que mirar: el ticket no cambia cómo se ve ningún componente. P-1 se mira en la integración continua
    tras el push, y P-3 con la revisión adversarial.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- En el último ticket (E4-H3.T4), `/openspec-archive-change` y el pull request de la historia.
