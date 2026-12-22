# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e2/e2-h4-know-job-deadlines`, con un pull request al terminar el
último ticket. Las tareas de verificación del final de cada grupo no producen commit salvo
que cambien ficheros.

La rama sale del propose de E2-H3. E2-H4 se implementa después de E2-H3, no a la vez: las
dos tocan `job.py`, `calculation.py` y `job_page.py`. El código de E2-H3 (y con él el de
E2-H2) se trae con un merge de su rama, o de `main` si ya está fusionada, nunca con un
rebase de esta rama una vez subida: hace falta antes de empezar este cambio, porque
E2-H4.T1 usa los datos de prueba de E2-H3 (tarea 1.2 de su cambio).

## 1. E2-H4.T1 · El total de horas y los plazos del encargo

- [x] 1.1 Añadir al glosario el término «Total de horas» (`total_hours`), con la aprobación
  del usuario, y a `Job` el método `total_hours()`, que suma las horas de todas las órdenes
  de todos sus entregables (design, decisión 1). Tests en `tests/domain/test_job.py` con los
  scenarios de `calculations` «Total de horas del contrato 20240024», «Total de horas del
  contrato 20230023», «Las horas de una orden a 0 €/h cuentan» y «Total de horas de un
  encargo sin horas», con los encargos de prueba de E2-H3, y el total después de quitar la
  140-109 de la «Perspectiva baño 4K» (33 horas, CA-6) y de cambiar su 140-110 a 6,8 horas
  (32 horas, CA-7). Se verifica con esos tests en verde y el término en el glosario.
- [x] 1.2 Añadir a `calculation.py` las reglas `turnaround_days(total_hours)`, el total
  entre 8 redondeado hacia arriba con `ROUND_CEILING`, y `revision_days(turnaround_days)`,
  el doble, las dos como `int` (design, decisión 1). Tests en
  `tests/domain/test_calculation.py` con los scenarios de `calculations` «Plazo de
  realización del contrato 20240024», «Plazo de realización del contrato 20230023», «Unas
  horas justas dan días enteros, y una centésima más da otro día», «Plazo de realización de
  un encargo sin horas», «Plazo de cambios del contrato 20240024» y «Plazo de cambios de un
  encargo sin horas». Se verifica con esos tests en verde.
- [x] 1.3 Añadir a `Job` `turnaround_days()` y `revision_days()`, que usan esas reglas con
  su total de horas (design, decisión 1). Tests en `tests/domain/test_job.py` con los
  plazos de los encargos de CA-1 (5 y 10), CA-2 (4 y 8), CA-4 (0 y 0), CA-5 (1 y 2) y CA-7
  (4 y 8). Se verifica con esos tests en verde.
- [x] 1.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1,
  C-DOM-2 y C-DOM-3.
  - Comprobado el 22/12/2026, con 849 tests en `./tests.sh` y todos los commits con el ámbito
    `E2-H4.T1`:
    - P-1: `./tests.sh` en verde en local (Ruff, formato, los tres niveles y la prueba de humo);
      la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-22-adversarial-review-E2-H4.T1.md`. AR-1 (Major) está corregido y AR-2
      (Minor) aceptado, con la aprobación del usuario.
    - P-4: cada tarea tiene su commit (1.1 `f7a503c`, 1.2 `427e5a2`, 1.3 `9868ef2`); los arreglos
      de AR-1 y AR-2 tienen los suyos (`20dbbcf` y `a991db5`).
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: `total_hours` entra en el glosario como «Total de horas»; `turnaround_days` y
      `revision_days` son los de «En código».
    - N-FUN-1: cada scenario de `calculations` tiene su test, en
      `tests/domain/test_calculation.py` y `tests/domain/test_job.py`, con los encargos de
      `tests/reference_jobs.py`.
    - N-FUN-2: queda para el final de la historia (tarea 3.5).
    - C-DOM-1: `tests/domain/test_layers.py` pasa. C-DOM-2: las horas son `Decimal` y solo
      `calculation.py` redondea; el plazo, hacia arriba como dicen RF-18 y ADR-0012. C-DOM-3: no
      entra ninguna fecha.

## 2. E2-H4.T2 · Ver los plazos del encargo

- [x] 2.1 Añadir a `formats.py` `format_total_hours(hours)` y `format_working_days(days)`,
  con su singular y su plural (design, decisión 2). Tests en `tests/domain/test_formats.py`
  con «1 hora», «33,2 horas», «26,85 horas», «33 horas», «0 horas», «1 día laborable», «5
  días laborables» y «0 días laborables». Se verifica con esos tests en verde.
- [x] 2.2 Añadir `JobDeadlines` en `contractmaker/ui/job_deadlines.py`, con sus estados en el
  docstring y en el catálogo de estados («sin horas», «con horas») (design, decisiones 2 y
  5). Tests en `tests/ui` con los scenarios de `estimates` «Los plazos cuadran con el
  contrato 20240024», «Los plazos cuadran con el contrato 20230023» y «Un encargo sin horas
  tiene los plazos a cero», con los encargos de prueba de E2-H3. Se verifica con esos tests
  en verde.
- [x] 2.3 Poner `JobDeadlines` en `JobPage`, detrás de `JobAmounts` (design, decisión 2), y
  añadir `JobDeadlines` a la tabla de componentes del dominio de `docs/interfaz.md`, con la
  aprobación del usuario (C-UI-5). Tests en `tests/ui` con el scenario «El total de horas y
  los plazos solo se leen» (`estimates`): en el bloque no hay ningún campo. Se verifica con
  esos tests en verde.
- [x] 2.4 Añadir al test de `tests/browser` sin desplazamiento horizontal la página de un
  encargo con el bloque de los plazos (RNF-9, C-UI-3, ADR-0021). Se verifica con
  `./tests-browser.sh` en verde.
- [x] 2.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-1, CA-2, CA-4 y CA-8; con `./components.sh`, los
  estados de `JobDeadlines` y de `JobPage`.
  - Comprobado el 22/12/2026, con 863 tests en `./tests.sh` y 16 en `./tests-browser.sh`, y todos
    los commits con el ámbito `E2-H4.T2`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-22-adversarial-review-E2-H4.T2.md`. AR-1 está corregido (`0a90bf0`) y
      AR-2 decidido y escrito en la spec (`c4f8731`); con ellos, 865 tests en `./tests.sh`.
    - P-4: cada tarea con commit tiene el suyo (2.1 `30b0ce3`, 2.2 `1be9c7d`, 2.3 `8068617`, 2.4
      `70e90d2`).
    - P-5: ni emails, ni IBAN ni firmas en el diff. P-6: no entra ningún término nuevo.
    - N-FUN-1: los scenarios de CA-1, CA-2, CA-4 y CA-8 tienen su test.
    - N-FUN-2: recorrido con la herramienta arrancada con `start.sh` y Google Chrome sin interfaz a
      1366 × 768, manejado con un script de un solo uso. CA-1, CA-2 y CA-4 con encargos ya
      guardados (las horas, las de `tests/reference_jobs.py`); CA-8, sin ningún campo en el bloque,
      y escribir sobre los valores no cambia nada. Sin errores en la consola.
    - C-UI-1: textos en castellano, con las horas con coma. C-UI-2: `tests/ui/test_job_deadlines.py`.
      C-UI-3: sin desplazamiento horizontal. C-UI-4: ningún color literal. C-UI-5: estados en el
      docstring y en el catálogo, y `JobDeadlines` en la guía. C-UI-6: lista de revisión manual
      pasada sobre «sin horas», «con horas» y los estados de `JobPage`, con capturas de
      `./components.sh`.

## 3. E2-H4.T3 · Recalcular los plazos con cada cambio

- [x] 3.1 Añadir `JobDeadlines.refresh()`, que cambia el texto de sus tres valores sin
  volver a pintar el bloque, y apuntarlo en `JobPage` con `JobSaver.on_save` (design,
  decisión 3). Tests en `tests/ui` con los scenarios de `estimates` «El plazo de realización
  redondea hacia arriba, y el de cambios es el doble», «Las horas de una orden a 0 €/h
  cuentan para el plazo», «Al cambiar unas horas, los plazos se recalculan solos», «Al
  quitar un entregable, los plazos se recalculan solos» y «Al quitar una orden, el total de
  horas baja», sin volver a cargar la página; y el test de E2-H3 que escribe horas en una
  orden y, sin salir del campo, quita un entregable pasa a comprobar también los plazos.
  Se verifica con esos tests en verde.
- [x] 3.2 Test en `tests/ui` con el scenario «Los plazos recalculados incluyen lo confirmado
  en otra pestaña» (`estimates`), con dos pestañas. Se verifica con ese test en verde.
- [x] 3.3 Test en `tests/ui` con el scenario «Los plazos se actualizan en 1 segundo o menos
  en un encargo grande» (`estimates`): con 10 entregables de 12 órdenes con horas, cambiar
  las horas de una orden pone al día los plazos. El tiempo se mide a mano en la tarea 3.4.
  Se verifica con ese test en verde.
- [x] 3.6 E2-H4 es la última historia de E2 (N-FUN-3, que la propuesta no recogió):
  `tests/ui/test_e2_journey.py` recorre el «Terminada cuando» de E2 desde la pantalla de
  inicio hasta lo que hay en disco, con las horas del contrato 20240024. Se verifica con ese
  test en verde.
- [x] 3.4 Medir RNF-5 con un encargo de 10 entregables con 12 órdenes: desde que se sale del
  campo de horas hasta que se ven el total de horas y los plazos nuevos, en Chrome, y
  anotarlo en `docs/prd/mediciones-rnf.md`. Se verifica con un resultado de 1 segundo o
  menos; si no cumple, se para.
- [x] 3.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-3, CA-5, CA-6, CA-7 y CA-9, y los plazos con dos
  pestañas; y, al terminar la historia, N-FUN-2 de E2-H4.T1.
  - Comprobado el 22/12/2026, con 873 tests en `./tests.sh` y 16 en `./tests-browser.sh`, y todos
    los commits con el ámbito `E2-H4.T3`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-22-adversarial-review-E2-H4.T3.md`. AR-1 está corregido con la medición.
    - P-4: cada tarea con commit tiene el suyo (3.1 `57abd85`, 3.2 `09acfe7`, 3.3 `9224a5b`, 3.6
      `d7697ba` y 3.4).
    - P-5: ni emails, ni IBAN ni firmas en el diff. P-6: no entra ningún término nuevo.
    - N-FUN-1: los scenarios de CA-3, CA-5, CA-6, CA-7 y CA-9 tienen su test.
    - N-FUN-2: recorrido con la herramienta arrancada con `start.sh` y Google Chrome sin interfaz a
      1366 × 768, manejado con un script de un solo uso: CA-3, CA-5, CA-6, CA-7, CA-9 y las dos
      pestañas, con los valores esperados y sin errores en la consola. Con él queda también el de
      E2-H4.T1.
    - N-FUN-3: `tests/ui/test_e2_journey.py` (tarea 3.6).
    - C-UI-1: textos en castellano, con las horas con coma. C-UI-2: no hay pantallas ni
      componentes nuevos; `refresh()` se prueba en `tests/ui/test_job_page.py`. C-UI-3: sin
      desplazamiento horizontal. C-UI-4: ningún color literal. C-UI-5: los estados de
      `JobDeadlines` no cambian. C-UI-6: lista de revisión manual pasada sobre «sin horas», «con
      horas» y los estados de `JobPage`, con capturas de `./components.sh`.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E2-H4.T3), `/openspec-archive-change` y el pull request de la
  historia, que se archiva después de E2-H2 y E2-H3.
