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
- [ ] 1.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1,
  C-DOM-2 y C-DOM-3.

## 2. E2-H4.T2 · Ver los plazos del encargo

- [ ] 2.1 Añadir a `formats.py` `format_total_hours(hours)` y `format_working_days(days)`,
  con su singular y su plural (design, decisión 2). Tests en `tests/domain/test_formats.py`
  con «1 hora», «33,2 horas», «26,85 horas», «33 horas», «0 horas», «1 día laborable», «5
  días laborables» y «0 días laborables». Se verifica con esos tests en verde.
- [ ] 2.2 Añadir `JobDeadlines` en `contractmaker/ui/job_deadlines.py`, con sus estados en el
  docstring y en el catálogo de estados («sin horas», «con horas») (design, decisiones 2 y
  5). Tests en `tests/ui` con los scenarios de `estimates` «Los plazos cuadran con el
  contrato 20240024», «Los plazos cuadran con el contrato 20230023» y «Un encargo sin horas
  tiene los plazos a cero», con los encargos de prueba de E2-H3. Se verifica con esos tests
  en verde.
- [ ] 2.3 Poner `JobDeadlines` en `JobPage`, detrás de `JobAmounts` (design, decisión 2), y
  añadir `JobDeadlines` a la tabla de componentes del dominio de `docs/interfaz.md`, con la
  aprobación del usuario (C-UI-5). Tests en `tests/ui` con el scenario «El total de horas y
  los plazos solo se leen» (`estimates`): en el bloque no hay ningún campo. Se verifica con
  esos tests en verde.
- [ ] 2.4 Añadir al test de `tests/browser` sin desplazamiento horizontal la página de un
  encargo con el bloque de los plazos (RNF-9, C-UI-3, ADR-0021). Se verifica con
  `./tests-browser.sh` en verde.
- [ ] 2.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-1, CA-2, CA-4 y CA-8; con `./components.sh`, los
  estados de `JobDeadlines` y de `JobPage`.

## 3. E2-H4.T3 · Recalcular los plazos con cada cambio

- [ ] 3.1 Añadir `JobDeadlines.refresh()`, que cambia el texto de sus tres valores sin
  volver a pintar el bloque, y apuntarlo en `JobPage` con `JobSaver.on_save` (design,
  decisión 3). Tests en `tests/ui` con los scenarios de `estimates` «El plazo de realización
  redondea hacia arriba, y el de cambios es el doble», «Las horas de una orden a 0 €/h
  cuentan para el plazo», «Al cambiar unas horas, los plazos se recalculan solos», «Al
  quitar un entregable, los plazos se recalculan solos» y «Al quitar una orden, el total de
  horas baja», sin volver a cargar la página; y el test de E2-H3 que escribe horas en una
  orden y, sin salir del campo, quita un entregable pasa a comprobar también los plazos.
  Se verifica con esos tests en verde.
- [ ] 3.2 Test en `tests/ui` con el scenario «Los plazos recalculados incluyen lo confirmado
  en otra pestaña» (`estimates`), con dos pestañas. Se verifica con ese test en verde.
- [ ] 3.3 Test en `tests/ui` con el scenario «Los plazos se actualizan en 1 segundo o menos
  en un encargo grande» (`estimates`): con 10 entregables de 12 órdenes con horas, cambiar
  las horas de una orden pone al día los plazos. El tiempo se mide a mano en la tarea 3.4.
  Se verifica con ese test en verde.
- [ ] 3.4 Medir RNF-5 con un encargo de 10 entregables con 12 órdenes: desde que se sale del
  campo de horas hasta que se ven el total de horas y los plazos nuevos, en Chrome, y
  anotarlo en `docs/prd/mediciones-rnf.md`. Se verifica con un resultado de 1 segundo o
  menos; si no cumple, se para.
- [ ] 3.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-3, CA-5, CA-6, CA-7 y CA-9, y los plazos con dos
  pestañas; y, al terminar la historia, N-FUN-2 de E2-H4.T1.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E2-H4.T3), `/openspec-archive-change` y el pull request de la
  historia, que se archiva después de E2-H2 y E2-H3.
