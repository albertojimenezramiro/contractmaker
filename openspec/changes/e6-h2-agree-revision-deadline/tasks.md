# Tasks

## 1. E6-H2.T1 · El plazo de cambios acordado

- [x] 1.1 Añadir a `Job` `agreed_revision_days`, `set_agreed_revision_days()` y `JobRushError`, y hacer que
  `revision_days()` devuelva el acordado solo en un no urgente (design, decisión 1). Tests en
  `tests/domain/test_job.py` con los scenarios de «Plazo de cambios acordado». Añadir al glosario «Plazo de
  cambios acordado», en «Plazo de cambios».
- [x] 1.2 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1, C-DOM-2 y C-DOM-3.
  - `./tests.sh` sobre `c816bfb`: 1639 en verde (26/12/2026), con las pruebas de humo y las comprobaciones de la
    imagen.
  - DoD: P-2, P-4 a P-6 y C-DOM-1 a C-DOM-3 cumplen. N-FUN-1 no aplica todavía: el ticket no cierra ningún criterio.
    N-FUN-2 queda para el final de la historia. P-1 se mira en la integración continua tras el push, y P-3 es el
    informe de la revisión adversarial, en `reports/`.

## 2. E6-H2.T2 · Guardar el plazo de cambios acordado

- [x] 2.1 Añadir la migración 9 (design, decisión 3) y pasar a 9 la versión que esperan los tests. Test en
  `tests/integration/test_migrations.py` con el scenario «Base de datos anterior al plazo de cambios acordado»,
  con su copia previa. Ajustar las fixtures que simulan bases de datos anteriores para que quiten también la
  columna nueva. En el modelo de datos del `README.md`, cambiar `manual_turnaround_days` y `manual_revision_days`
  por `agreed_turnaround_days` y `agreed_revision_days`, y poner al día la frase que los llama propuesta.
- [x] 2.2 Guardar y leer el plazo de cambios acordado en `SqliteJobRepository` y copiarlo en
  `InMemoryJobRepository`. Tests en `tests/integration/test_job_repository.py`, con los dos repositorios, de
  ponerlo, quitarlo y conservarlo en un encargo urgente.
- [x] 2.3 Test en `tests/integration/test_durability.py` con el scenario «Cierre forzado después de acordar el
  plazo de cambios».
- [x] 2.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DAT-1 y C-DAT-2.
  - `./tests.sh` sobre `37d3654`: 1657 en verde (26/12/2026), con las pruebas de humo y las comprobaciones de la
    imagen.
  - DoD: P-2, P-4, P-5, P-6, C-DAT-1 (migración 9, con su test desde la versión 8 y su copia previa) y C-DAT-2
    (`add`, `save`, `get` y `list_jobs`, con los dos repositorios) cumplen. N-FUN-1 no aplica todavía: el ticket no
    cierra ningún criterio. N-FUN-2 queda para el final de la historia. P-1 se mira en la integración continua tras
    el push, y P-3 es el informe de la revisión adversarial, en `reports/`.

## 3. E6-H2.T3 · Poner el plazo de cambios en la página

- [x] 3.1 Convertir `AgreedTurnaroundField` en `AgreedDaysField` con `AgreedDays`, solo con el plazo de
  realización (design, decisión 4), y actualizar el catálogo de estados y la guía de interfaz (§4). Sin cambio de
  comportamiento: los tests de E4-H3 pasan sin tocarlos.
- [x] 3.2 Poner en `JobDeadlines` el campo del plazo de cambios acordado, de solo lectura con «PDF generado», con
  sus estados en el catálogo. Tests en `tests/ui/test_job_deadlines.py` con los scenarios de `estimates`,
  ajustando los de E4-H3 que esperan un encargo no urgente sin ningún campo.
- [x] 3.3 Tests en `tests/ui` con el scenario «El contrato dice el plazo de cambios acordado» (`contracts`) y, de
  `jobs`, «Si no se puede guardar el plazo de cambios acordado, se avisa» y «El plazo de cambios acordado se
  conserva aunque la herramienta se cierre de golpe».
- [x] 3.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6. A mano, con `./start.sh` y Chrome a
  1366 × 768: CA-1 a CA-8, CA-11, CA-17 y CA-18, y entrar y salir del campo sin escribir.
  - `./tests.sh` (1674 tests, lint, formato y prueba de humo) y `./tests-browser.sh` (29 tests), en verde
    (26/12/2026).
  - A mano (26/12/2026), la herramienta arrancada con `./start.sh`, configuración de ejemplo, Google Chrome 156 sin
    interfaz a 1366 × 768, manejado por el agente: CA-1 a CA-8, CA-11, CA-17 y CA-18 cumplen, con las cifras de los
    criterios, y entrar y salir del campo vacío no acuerda nada. CA-11, leyendo el PDF; CA-17, matando el
    contenedor; CA-18, quitando el permiso de escritura al directorio de datos. Sin errores de consola ni
    desplazamiento horizontal.
  - Con `./components.sh`, los estados de `AgreedDaysField` y `JobDeadlines`: la lista de la guía (§7) cumple.
  - Tests anteriores que cambian, porque la página de un encargo no urgente tiene un campo más: además de los de
    E4-H3 que prevé el diseño, los tres que enumeran todos los campos de la página (uno de ellos, el recorrido de
    E3, `test_e3_journey.py`) suman el del plazo de cambios. En `tests/browser`, el test de «PDF generado» escribe
    solo en los campos a la vista.
  - El campo ya registra su corrección, «el plazo de cambios», porque va en `AgreedDays` (design, decisión 4). Que
    sustituya al motivo nuevo, y sus tests, siguen en la 4.2.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6 cumplen. P-1 se mira en la integración continua tras
    el push, y P-3 con la revisión adversarial.

## 4. E6-H2.T4 · El plazo de cambios al generar el contrato

- [x] 4.1 Añadir `ObstacleReason.REVISION_DAYS_BELOW_TURNAROUND` a `contract_obstacles()` y su texto en
  `ContractGeneration` (design, decisión 2). Tests en `tests/domain/test_job.py` y, en
  `tests/ui/test_contract_generation.py`, con los scenarios de «Un plazo de cambios menor que el de realización
  impide generar».
- [x] 4.2 Dar a `PageFields` la corrección del campo, que sustituye a ese motivo (design, decisión 4). Tests en
  `tests/ui/test_contract_generation.py` con los scenarios de «Un plazo de cambios no válido impide generar
  mientras el encargo no es urgente», también marcando la urgencia sin salir antes del campo.
  - De la revisión de T3 (AR-1): el test compara el texto exacto del aviso.
- [x] 4.3 Tests con los scenarios de `jobs` «El plazo de cambios acordado de un encargo con “PDF generado”» y «Un
  cambio de proyecto en una ventana atrasada conserva el plazo de cambios», los de dos ventanas con dos ventanas.
- [x] 4.4 Añadir `tests/ui/test_e6_journey.py`, que recorre el «Terminada cuando» del README de E6 (N-FUN-3).
- [x] 4.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, N-FUN-3, C-DOM-1 a C-DOM-3 y C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-9, CA-10 y CA-12 a CA-16.
  - `./tests.sh` sobre `ed712bb` (1694 tests, lint, formato y prueba de humo) y `./tests-browser.sh` (29 tests), en
    verde (26/12/2026).
  - A mano (26/12/2026), la herramienta arrancada con `./start.sh` sobre un directorio de datos temporal, configuración
    de ejemplo, Google Chrome 156 sin interfaz a 1366 × 768, manejado por el agente: CA-9, CA-10 y CA-12 a CA-16
    cumplen. CA-10 y CA-14, también leyendo el PDF, sin plazo de cambios; CA-16, con dos ventanas. Sin errores de
    consola ni desplazamiento horizontal.
  - El aviso nuevo cabe en el estado «falta algo» de `ContractGeneration`; ningún componente gana estados.
  - N-FUN-3: `tests/ui/test_e6_journey.py`.
  - DoD: P-2, P-4 a P-6, N-FUN-1 a N-FUN-3, C-DOM-1 a C-DOM-3 y C-UI-1 a C-UI-6 cumplen. P-1 se mira en la
    integración continua tras el push, y P-3 con la revisión adversarial.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- En el último ticket (E6-H2.T4), `/openspec-archive-change` y el pull request de la historia.
