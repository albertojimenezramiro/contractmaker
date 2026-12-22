# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e2/e2-h3-know-job-price`, con un pull request al terminar el
último ticket. Las tareas de verificación del final de cada grupo no producen commit salvo
que cambien ficheros.

La rama sale del propose de E2-H2. El código de E2-H2 se trae con un merge de su rama, o de
`main` si ya está fusionada, nunca con un rebase de esta rama una vez subida: hace falta
antes de cerrar E2-H3.T2 (el recorrido a mano de CA-1 y CA-2) y antes de la tarea 3.3.

## 1. E2-H3.T1 · Los importes del encargo

- [x] 1.1 Añadir a `calculation.py` las reglas `vat(base)` y `deposit(total)`, que redondean
  al céntimo con el medio céntimo hacia arriba y dan `InvalidQuantityError` si el importe no
  cabe (design, decisión 1). Tests en `tests/domain/test_calculation.py` con los scenarios
  de `calculations` «IVA del contrato 20240024», «IVA con el medio céntimo», «IVA del
  contrato 20230023», y el anticipo de «Pagos del contrato 20240024» y «Un total con
  céntimo impar». Se verifica con esos tests en verde.
- [x] 1.2 Añadir en `tests/` la función de ayuda que monta los encargos de los contratos
  20240024 y 20230023 con todas sus horas, copiadas de
  `docs/flujo actual/ejemplos/presupuestos/` (design, decisión 4), con un test que comprueba
  el importe de cada entregable (159,40 €, 117,60 €, 93,40 €, 373,50 € y 82,20 €). Se
  verifica con ese test en verde.
- [x] 1.3 Añadir a `Job` `subtotal()`, `vat()`, `total()`, `deposit()` y `final_payment()`
  (design, decisión 1). Tests en `tests/domain/test_job.py` con los scenarios de
  `calculations` «Subtotal del contrato 20240024», «Subtotal de un encargo sin horas»,
  «Pagos del contrato 20240024», «Un total con céntimo impar», «Pagos de un encargo sin
  horas», «Importe total del contrato 20240024» e «Importe total con el IVA redondeado
  hacia arriba», con los encargos de la tarea 1.2, más los precios de CA-2, CA-4, CA-5 y
  CA-10, y que el anticipo y el último pago suman siempre el total. Se verifica con esos
  tests en verde.
- [x] 1.4 Quitar `job_total` de `calculation.py` y hacer que `JobList` pinte `job.total()`
  (design, decisión 1). Los tests de «Encargo sin entregables» y «Entregables sin órdenes de
  trabajo» pasan a usar `job.total()`. Se verifica con `./tests.sh` en verde y con
  `grep -rn job_total contractmaker tests` sin resultados.
- [x] 1.5 Hacer que `Job.set_hours` rechace con `InvalidQuantityError`, sin cambiar nada,
  unas horas con las que no se pueden calcular el subtotal, el IVA, el total y los pagos del
  encargo (design, decisión 1; hallazgo AR-1 de la revisión adversarial). Tests en
  `tests/domain/test_job.py` con un encargo de dos entregables que caben por separado y no
  juntos y con unas horas cuyo total con el IVA no cabe, y en `tests/ui/test_job_page.py` con
  los scenarios «Unas horas cuyo total del encargo no se puede calcular no cambian la orden»
  y «Unas horas con las que dos entregables no caben juntos no cambian la orden»
  (`estimates`), con la lista de encargos abriéndose después. Se verifica con esos tests en
  verde.
- [x] 1.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1,
  C-DOM-2, C-DOM-3 y la condición propia del ticket (el design decide quién da los importes
  del encargo: decisión 1).
  - Comprobado el 22/12/2026, con 745 tests en `./tests.sh` y todos los commits con el ámbito
    `E2-H3.T1`:
    - P-1: `./tests.sh` en verde en local (Ruff, formato, los tres niveles y la prueba de humo);
      la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF, RNF o ADR.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-22-adversarial-review-E2-H3.T1.md`. Sus tres hallazgos (AR-1 y AR-2, Major,
      y AR-3, Minor) están corregidos con la aprobación del usuario. AR-1 añadió un scenario a
      `estimates` y esta tarea 1.5; las correcciones no pasaron por otra revisión.
    - P-4: cada tarea tiene su commit (1.1 `e54ddbf`, 1.2 `64f0525`, 1.3 `143090b`, 1.4 `d266d28`,
      1.5 `68db75b`); los arreglos de AR-2 y AR-3 y el cambio de los artefactos de AR-1 tienen los
      suyos (`27ab7f2`, `190fb69` y `f43e268`).
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: `subtotal`, `vat`, `total`, `deposit` y `final_payment` son los de «En código» del
      glosario; no entra ningún término nuevo.
    - N-FUN-1: cada scenario de `calculations` de T1 tiene su test: los de las reglas, en
      `tests/domain/test_calculation.py`, y los del encargo, en `tests/domain/test_job.py` con los
      encargos de `tests/reference_jobs.py`; los dos scenarios de AR-1, en `tests/domain/test_job.py`
      y en `tests/ui/test_job_page.py`.
    - N-FUN-2: queda para el final de la historia (tarea 3.7), junto con los criterios de T2 y T3.
    - C-DOM-1: `tests/domain/test_layers.py` pasa. C-DOM-2: los importes son `Decimal` y solo
      `calculation.py` redondea, con `ROUND_HALF_UP`. C-DOM-3: no entra ninguna fecha.
    - Condición propia: el encargo da sus importes (`subtotal()`, `vat()`, `total()`, `deposit()` y
      `final_payment()`) y `calculation.py` solo tiene las reglas que redondean (decisión 1);
      `job_total` ya no existe.

## 2. E2-H3.T2 · Ver el precio del encargo

- [x] 2.1 Añadir `JobAmounts` en `contractmaker/ui/job_amounts.py`, con sus estados en el
  docstring y en el catálogo de estados («sin horas», «con importes») (design, decisiones 2
  y 5). Tests en `tests/ui` con los scenarios de `estimates` «El precio del encargo cuadra
  con el contrato 20240024», «El precio del encargo cuadra con el contrato 20230023», «El
  IVA y el anticipo se redondean con el medio céntimo hacia arriba» y «Un encargo sin horas
  tiene todos los importes a cero», con los encargos de la tarea 1.2. Se verifica con esos
  tests en verde.
- [x] 2.2 Poner `JobAmounts` en `JobPage`, detrás de la documentación requerida (design,
  decisión 2), y añadir `JobAmounts` a la tabla de componentes del dominio de
  `docs/interfaz.md`, con la aprobación del usuario (C-UI-5). Tests en `tests/ui` con el
  scenario «Los importes del encargo solo se leen» (`estimates`): en el bloque no hay ningún
  campo. Se verifica con esos tests en verde.
- [x] 2.3 Test en `tests/ui/test_job_list.py` con el scenario «La lista muestra el total
  calculado del encargo» (`jobs`), con el encargo de la tarea 1.2. Se verifica con ese test
  en verde.
- [x] 2.4 Añadir al test de `tests/browser` sin desplazamiento horizontal la página de un
  encargo con el bloque del precio (RNF-9, C-UI-3, ADR-0021). Se verifica con
  `./tests-browser.sh` en verde.
- [x] 2.5 Medir la lista con 500 encargos de 10 entregables con 12 órdenes con horas, en
  Chrome y como las mediciones anteriores, y añadir la fila a RNF-6 en
  `docs/prd/mediciones-rnf.md`. Se verifica con un resultado de 2 segundos o menos; si no
  cumple, se para y se aplica lo que dice ADR-0016.
- [x] 2.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768, y con el código de E2-H2 ya traído: CA-1, CA-2,
  CA-3, CA-6, CA-7 y CA-8; con `./components.sh`, los estados de `JobAmounts` y de
  `JobPage`.
  - Comprobado el 22/12/2026, con 814 tests en `./tests.sh` y 16 en `./tests-browser.sh`, y todos los
    commits con el ámbito `E2-H3.T2`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-22-adversarial-review-E2-H3.T2.md`.
    - P-4: cada tarea con commit tiene el suyo (2.1 `1be56d3`, 2.2 `6c56f5c` y la fila de la guía,
      2.3 `f4a900f`, 2.4 `40a01ab`, 2.5 `4b43122`).
    - P-5: ni emails, ni IBAN ni firmas en el diff. P-6: no entra ningún término nuevo.
    - N-FUN-1: los scenarios de CA-1, CA-2, CA-3, CA-6, CA-7 y CA-8 tienen su test.
    - N-FUN-2: recorrido con la herramienta arrancada con `start.sh` y Google Chrome sin interfaz a
      1366 × 768, manejado con un script de un solo uso. CA-1 y CA-2 con los encargos de
      `tests/reference_jobs.py` ya guardados; CA-3 escribiendo sus horas en la página y volviendo a
      cargarla; CA-6; CA-7 en la lista, con 448,18 €, 551,40 €, 124,03 € y 0,00 €; CA-8, sin ningún
      campo en el bloque. Sin errores en la consola.
    - C-UI-1: textos en castellano e importes como «1.234,56 €». C-UI-2: `tests/ui/test_job_amounts.py`.
      C-UI-3: sin desplazamiento horizontal. C-UI-4: ningún color literal. C-UI-5: estados en el
      docstring y en el catálogo, y `JobAmounts` en la guía. C-UI-6: lista de revisión manual pasada
      sobre «sin horas», «con importes» y los estados de `JobPage`, con capturas de `./components.sh`.

## 3. E2-H3.T3 · Recalcular el precio con cada cambio

- [x] 3.1 Añadir a `JobSaver` `on_save(callback)`, que llama a las funciones apuntadas
  después de cada `save()`, vaya bien o mal el guardado, y también en un `retry()` que no
  guarda (design, decisión 3). Tests en `tests/ui` de los tres casos. Se verifica con esos tests
  en verde.
- [x] 3.2 Añadir `JobAmounts.refresh()`, que pone los cinco importes con
  `Amount.set_value()` sin volver a pintar el bloque, y apuntarlo en `JobPage` con
  `on_save` (design, decisiones 2 y 3). Tests en `tests/ui` con los scenarios de
  `estimates` «Al cambiar unas horas, el precio se recalcula solo» y «Al quitar un
  entregable, el precio se recalcula solo», sin volver a cargar la página; uno con el
  guardado que falla, en el que el precio muestra el cambio; y uno que escribe horas en una
  orden y, sin salir del campo, quita un entregable, y comprueba que lo escrito sigue. Se
  verifica con esos tests en verde.
- [x] 3.3 Con el código de E2-H2.T4 ya traído, tests en `tests/ui` con los scenarios de
  `estimates` «Al quitar una orden con horas, el precio se recalcula solo», «El precio
  recalculado incluye lo confirmado en otra pestaña» y «Al salir de un campo sin tocarlo,
  el precio incluye lo confirmado en otra pestaña», los dos últimos con dos pestañas. Se
  verifica con esos tests en verde; si alguno falla porque quitar una orden no pasa por
  `JobSaver.save()`, se para: es un cambio en E2-H2.
- [x] 3.4 Test en `tests/ui` con el scenario «El precio se actualiza en 1 segundo o menos en
  un encargo grande» (`estimates`): con 10 entregables de 12 órdenes con horas, cambiar las
  horas de una orden pone al día el precio. El tiempo se mide a mano en la tarea 3.6. Se
  verifica con ese test en verde.
- [x] 3.5 Añadir a `docs/interfaz.md` (§5, «Editar») el patrón «lo que la página calcula se
  pone al día cuando la página guarda y al salir de un campo», con la aprobación del usuario (design, decisión 3;
  C-UI-5). Se verifica con el texto aprobado en la guía.
- [x] 3.6 Medir RNF-5 con un encargo de 10 entregables con 12 órdenes: desde que se sale del
  campo de horas hasta que se ve el total nuevo del encargo, en Chrome, y anotarlo en
  `docs/prd/mediciones-rnf.md`. Se verifica con un resultado de 1 segundo o menos; si no
  cumple, se para.
- [x] 3.7 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-4, CA-5, CA-9 y CA-10, y el precio con dos
  pestañas; y, al terminar la historia, N-FUN-2 de E2-H3.T1.
  - Comprobado el 22/12/2026, con 828 tests en `./tests.sh` y 16 en `./tests-browser.sh`, y todos los
    commits con el ámbito `E2-H3.T3`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-22-adversarial-review-E2-H3.T3.md`.
    - P-4: cada tarea con commit tiene el suyo (3.1 `affb954`, 3.2 `61e2cb9`, 3.3 `ddcb962`,
      3.4 `c714b34`, 3.6 `bbb5f89`, y la 3.5 con la guía y estas notas).
    - P-5: ni emails, ni IBAN ni firmas en el diff. P-6: no entra ningún término nuevo.
    - N-FUN-1: los scenarios de CA-4, CA-5, CA-9 y CA-10 y los dos de dos pestañas tienen su test.
    - N-FUN-2: recorrido con la herramienta arrancada con `start.sh` y Google Chrome sin interfaz a
      1366 × 768, manejado con un script de un solo uso: CA-4 (277,00 €), CA-5 (363,40 €), CA-10
      (366,00 €, también al volver a cargar) y, con dos pestañas, el precio al salir de un campo sin
      tocarlo; CA-9, con la medición de la tarea 3.6. Sin errores en la consola. Con los recorridos de
      E2-H3.T2 quedan hechos todos los criterios, también los de E2-H3.T1.
    - C-UI-1, C-UI-3 y C-UI-4: no cambia ningún texto, disposición ni color. C-UI-2: tests en
      `tests/ui`. C-UI-5 y C-UI-6: `JobAmounts` no gana estados, y el patrón está en la guía con la
      aprobación del usuario.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E2-H3.T3), `/openspec-archive-change` y el pull request de la
  historia, que se archiva después de E2-H2.
