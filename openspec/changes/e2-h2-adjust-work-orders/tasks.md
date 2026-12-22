# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e2/e2-h2-adjust-work-orders`, con un pull request al terminar el
último ticket. Las tareas de verificación del final de cada grupo no producen commit salvo
que cambien ficheros.

## 1. E2-H2.T1 · Añadir y quitar órdenes de un entregable

- [x] 1.1 Añadir `Job.add_work_order` y `DuplicateWorkOrderError`, con la regla de la orden
  fijada y de su lugar compartida con `add_deliverable` (design, decisión 1). Tests en
  `tests/domain/test_job.py` (RF-14, RF-39, RF-41, RF-40): con las horas de CA-1, la 130-100
  con 0,1 h, la 130-102 con 0,2 y la 150-102 con 0,7 dan 2,20, 4,40 y 15,40 € y el
  entregable 159,40 €; una orden añadida entra sin horas, con la descripción y la tarifa
  que recibe; la 150-102 y después la 130-102 quedan en el orden del catálogo; añadir una
  orden que el entregable ya tiene da `DuplicateWorkOrderError` y no cambia nada, y a otro
  entregable sí se le añade; si otro entregable la tiene, entra con su descripción y su
  tarifa aunque el catálogo traiga otras; con el catálogo reordenado, su lugar se pone al
  día en todos los entregables que la tienen, sin tocar sus horas; un entregable quitado da
  `UnknownDeliverableError`; con «PDF generado» no se añade. Se verifica con `./tests.sh` en
  verde.
- [x] 1.2 Añadir `Job.remove_work_order` (decisión 1). Tests en `tests/domain/test_job.py`
  (RF-42, RF-39, RF-40): quitar la 140-109 con 0,2 h a 22,00 €/h baja el entregable 4,40 € y
  no cambia ningún otro; vuelta a añadir, entra sin horas entre la 140-108 y la 140-110;
  quitarlas todas deja el entregable sin líneas, a 0,00 €, y admite órdenes nuevas; CA-11,
  con un `WorkOrder` del catálogo a 25,00 €/h: si otro entregable conserva la orden, vuelve
  a 22,00 €/h, y si ninguno la tiene, a 25,00 €/h; una orden que el entregable no tiene da
  `UnknownWorkOrderError`; un entregable quitado da `UnknownDeliverableError`; con «PDF
  generado» no se quita. Se verifica con `./tests.sh` en verde.
- [x] 1.3 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DOM-1, C-DOM-2, C-DOM-3.
    - P-1: `./tests.sh` en verde en local (732 tests, lint, formato y prueba de humo); la integración
      continua, tras el push del ticket.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan RF-14, RF-39, RF-41 y RF-42,
      y los criterios CA-1 a CA-3, CA-6 a CA-9 y CA-11 que prueban en el dominio.
    - P-3: una revisión adversarial, PASS; informe en `reports/2026-12-22-adversarial-review-E2-H2.T1.md`.
      Su único hallazgo (AR-1, Minor) está cerrado con la aprobación del usuario, con un test (`d3cc261`).
    - P-4: 1.1 y 1.2 tienen su commit, `feat(E2-H2.T1)`; este, el de las notas, y la corrección de AR-1, el suyo.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: `WorkOrder`, `EstimateLine` y `Deliverable` son los de «En código» del glosario; no hay términos
      nuevos (`DuplicateWorkOrderError` y `UnknownWorkOrderError` siguen el nombre de `WorkOrder`).
    - N-FUN-1: T1 es solo dominio y no cierra ningún criterio entero; los scenarios que prueba (CA-1 a CA-3,
      CA-6 a CA-9, CA-11 y el cambio de lugar al añadir una orden) tienen su test en `tests/domain/test_job.py`,
      y los cierran T3 y T4 con la interfaz. N-FUN-2: no tiene capa de interfaz, así que se recorre al terminar
      la historia, junto con los de los demás tickets.
    - C-DOM-1: `tests/domain/test_layers.py` pasa. C-DOM-2: `job.py` no redondea ni usa `float`; los importes
      salen de `calculation.py`. C-DOM-3: no usa fechas ni reloj.

## 2. E2-H2.T2 · Las 29 órdenes de la plantilla en el catálogo

- [x] 2.1 Poner en `config-sample/catalogos.toml` las 7 categorías y las 29 órdenes de la
  plantilla de presupuesto (decisión 2). Tests en `tests/integration/test_configuration.py`
  (RF-32, ADR-0009): las categorías son la 100 a la 160, en ese orden y con sus nombres; las
  29 órdenes tienen, una por una, el código, la descripción y la tarifa de la plantilla, y
  ningún código se repite; los 8 tipos siguen trayendo de la 140-100 a la 140-111. Ajustar
  los tests que comprueban las posiciones con el catálogo de ejemplo (la 140-100 pasa de la
  1 a la 11) y los que cuentan sus órdenes. Se verifica con `./tests.sh` en verde.
- [x] 2.2 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-CFG-1, C-CFG-2.
    - P-1: `./tests.sh` en verde en local (734 tests, lint, formato y prueba de humo) y `./tests-browser.sh` en
      verde (10 tests), porque los tests con navegador también cargan el catálogo de ejemplo; la integración
      continua, tras el push del ticket.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan ADR-0009, RF-32, RF-33 y RF-41.
    - P-3: una revisión adversarial, PASS; informe en `reports/2026-12-22-adversarial-review-E2-H2.T2.md`.
      Sus dos hallazgos Minor: AR-1 (docstring y ticket que repetían la errata de H-57) corregido en el test (`b5ad60e`)
      y en el ticket, con la aprobación del usuario; AR-2 (posiciones de `dev/component_catalog.py`)
      se deja para T3, que ya toca ese fichero.
    - P-4: 2.1 tiene su commit, `feat(E2-H2.T2)`; este, el de las notas, la corrección de AR-1 y el informe, los suyos.
    - P-5: ni emails, ni IBAN ni firmas en el diff; son órdenes de trabajo y sus tarifas.
    - P-6: no hay términos nuevos; las categorías y las órdenes son `Category` y `WorkOrder` del glosario.
    - N-FUN-1: T2 no cierra ningún criterio entero; contribuye a CA-1, CA-2 y CA-4. Los scenarios «Catálogo de
      ejemplo» y «Los 8 tipos de entregable de la plantilla» (`configuration`) tienen su test en
      `tests/integration/test_configuration.py`: las 7 categorías en orden, las 29 órdenes una por una con su
      código, descripción y tarifa, sin códigos repetidos, y los 8 tipos con la 140-100 a la 140-111. N-FUN-2: no
      tiene capa de interfaz, así que se recorre al terminar la historia, con T3.
    - C-CFG-1: no hay claves ni valores nuevos, solo más entradas en el fichero, y las validaciones de siempre
      las cubren (código repetido, código de otra categoría, tarifa no válida); sus tests siguen en verde.
      C-CFG-2: `config-sample/catalogos.toml` trae las 29 órdenes, solo con datos de ejemplo.

## 3. E2-H2.T3 · Añadir una orden en la página

- [x] 3.1 Añadir `WorkOrderPicker` en `ui/estimate.py`, con sus estados en el docstring y en
  el catálogo de estados (decisión 3). Tests en `tests/ui/test_estimate.py` (RF-14, RF-32,
  ADR-0017): las opciones son las cabeceras de las 7 categorías y sus 29 órdenes, en orden,
  con el código, la descripción y la tarifa; las cabeceras y las órdenes ya puestas están en
  la lista de deshabilitadas; el botón está deshabilitado sin elegir y con una cabecera;
  elegir no añade; añadir llama con el `WorkOrder` elegido y vacía la elección. Test en
  `tests/browser` (RF-14, ADR-0021): en Chrome, una cabecera y una orden ya puesta no se
  pueden elegir. Si ese test no puede pasar con `:option-disable`, parar y proponer separar
  el desplegable en un ticket aparte (nota de riesgo). Añadir el componente a la guía de
  interfaz (§4) y el desplegable agrupado al patrón «Añadir desde el catálogo» (§5), con la
  aprobación del usuario. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 3.2 Hacer que `DeliverableEstimate.refresh()` quite, añada y mueva filas sin repintar
  las que siguen (decisión 4). Tests en `tests/ui/test_estimate.py` y
  `tests/ui/test_job_page.py` (RF-41, RNF-7, ADR-0016): con el catálogo reordenado, añadir
  otro entregable mueve las filas del primero sin cambiarlas, y lo escrito en un campo sin
  salir de él sigue ahí; una orden con otra descripción o tarifa se vuelve a dibujar. Se
  verifica con `./tests.sh` en verde.
- [x] 3.3 Poner el `WorkOrderPicker` en cada `DeliverableEstimate`, con las categorías que
  le pasan `JobPage` y `DeliverableList` (decisiones 3, 6 y 7), y poner al día los estados
  «con entregables» y «con datos» del catálogo. Tests en `tests/ui/test_job_page.py`,
  leyendo la base de datos (RF-14, RF-15, RF-17, RF-39, RNF-7): CA-1, CA-2, CA-3, CA-4 con
  el catálogo de ejemplo, CA-5 y CA-6; la orden añadida se guarda; añadir una orden no
  pierde lo escrito en otra fila sin salir del campo; dos pestañas añaden la misma orden y
  queda una sola vez. Se verifica con `./tests.sh` en verde.
- [x] 3.4 Añadir al test de `tests/browser` sin desplazamiento horizontal el desplegable de
  órdenes abierto (RNF-9, C-UI-3), y medir RNF-5 al añadir una orden en un encargo de 10
  entregables con 12 órdenes, anotándolo en `docs/prd/mediciones-rnf.md`. Se verifica con
  `./tests-browser.sh` en verde y la medición anotada.
- [x] 3.5 Poner el test de dominio del cambio de lugar al añadir una orden con las posiciones
  de un catálogo reordenado de verdad, y añadir el de la página (RF-39, RF-41): con la
  categoría 150 antes de la 140, añadir la 150-102 al segundo entregable la deja en los dos
  entre la 140-102 y la 140-103, y el primero conserva sus horas. Se verifica con
  `./tests.sh` en verde.
- [x] 3.6 Al poner al día la rejilla, también después de escribir unas horas, poner al día las
  horas y el importe de las filas que no se estén editando. Tests en `tests/ui/test_job_page.py`
  (RF-14, RF-21, RNF-7, ADR-0016): con dos pestañas, la segunda muestra las 8 horas de la primera
  al añadir una orden y al escribir otras, y lo escrito sin guardar no cambia. Se verifica con
  `./tests.sh` en verde.
- [x] 3.7 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-1 a CA-6, y con el teclado solo, elegir y añadir
  una orden; con `./components.sh`, los estados de `WorkOrderPicker`, `DeliverableEstimate`,
  `DeliverableList` y `JobPage`.
  - Comprobado el 22/12/2026, con 758 tests en `./tests.sh`, 13 en `./tests-browser.sh` y todos los commits con
    el ámbito `E2-H2.T3`:
    - A mano (guiado con un script de un solo uso), con `./start.sh` y Google Chrome 156 sin interfaz a
      1366 × 768: CA-1, la 130-100, la 130-102 y la 150-102 dan 2,20, 4,40 y 15,40 € y el entregable pasa de
      137,40 a 159,40 €, que se conserva al recargar; CA-2, la 150-102 entra sin horas, a 22,00 €/h y 0,00 €;
      CA-3, la 130-102 queda primera y la 150-102 última; CA-4, 29 órdenes bajo sus 7 categorías; CA-5, la
      categoría 140 no se puede elegir; CA-6, la 140-110 no se puede elegir en el entregable que la tiene y sí se
      añade al que no. Solo con el teclado se abre el desplegable, las flechas saltan las categorías, Enter
      elige, Tab llega a «Añadir orden» y Enter añade. Sin errores en la consola.
    - Con `./components.sh`, los estados de `WorkOrderPicker`, `DeliverableEstimate`, `DeliverableList` y
      `JobPage`, sin desplazamiento horizontal.
    - P-1: en verde en local; la integración continua, tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF, RNF o ADR.
    - P-3: una revisión adversarial, FAIL por un Blocker; informe en
      `reports/2026-12-22-adversarial-review-E2-H2.T3.md`. Sus ocho hallazgos están cerrados, cada uno con la
      decisión del usuario. Los arreglos no han pasado por otra revisión.
    - P-4: 3.1 a 3.6 tienen su commit; los de las notas y el informe, el suyo.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: no hay términos nuevos; «orden de trabajo» y «categoría» son los del glosario.
    - N-FUN-1: los scenarios de `estimates` de CA-1 a CA-6 y «Dos pestañas añaden la misma orden»
      (`job-storage`) tienen su test. N-FUN-2: CA-1 a CA-6, a mano arriba.
    - El scenario «Un cambio de lugar en el catálogo se aplica al añadir esa orden a otro entregable» no se cumplía
      con un catálogo reordenado de verdad. El usuario decidió ajustarlo al límite del diseño (tarea 3.5).
    - C-UI-1: textos en castellano, tarifas como «22,00 €/h». C-UI-2: `tests/ui/test_estimate.py` y
      `test_job_page.py`. C-UI-3: el test de `tests/browser` con el desplegable abierto. C-UI-4: ningún color
      literal. C-UI-5: los estados están en el catálogo y
      `WorkOrderPicker` y su patrón, en la guía de interfaz, con la aprobación del usuario. C-UI-6: lista de revisión manual pasada sobre esos estados. Al añadir con el teclado,
      el foco vuelve al desplegable (test en `tests/browser`).

## 4. E2-H2.T4 · Quitar una orden en la página

- [x] 4.1 Añadir «Quitar» a `EstimateLineRow`, que quita la orden y guarda, y pasar
  `_NOT_THE_SECOND_CLICK` a `ui/base.py` (decisiones 5 y 6). Tests en
  `tests/ui/test_estimate.py` y `tests/ui/test_job_page.py`, leyendo la base de datos
  (RF-42, RF-39, RNF-7): CA-7, sin ningún diálogo; CA-8; CA-9, con «Este entregable no tiene
  órdenes de trabajo.» y el desplegable, que sigue añadiendo; CA-11, con un catálogo
  cambiado y reiniciando; quitar una orden no pierde lo escrito en otra fila sin salir del
  campo; dos pestañas quitan la misma orden, sin error. Poner al día la guía de interfaz (§4
  y §5) con «Quitar» en cada orden, con la aprobación del usuario. Se verifica con
  `./tests.sh` en verde.
- [x] 4.2 Hacer que unas horas escritas en una orden que se ha quitado en otra pestaña
  quiten su fila (decisión 6). Test en `tests/ui/test_job_page.py` (RNF-7, ADR-0016): la fila
  se va sin error y las demás órdenes conservan sus horas, también en la base de datos. Se
  verifica con `./tests.sh` en verde.
- [x] 4.3 Test de CA-10 en `tests/integration/test_durability.py` (RNF-7, RF-14, RF-42, ADR-0016): un proceso añade la
  130-102 con 0,2 h y quita la 140-109, confirma que se ha guardado y se mata con `SIGKILL`;
  al abrir de nuevo el directorio de datos, el entregable tiene la 130-102 con 0,2 h y no
  tiene la 140-109. Se verifica con `./tests.sh` en verde.
- [x] 4.4 Añadir al test de `tests/browser` sin desplazamiento horizontal la columna de
  «Quitar», y un test con doble clic en «Quitar» que solo quita una orden (RNF-9, C-UI-3,
  ADR-0021). Se verifica con `./tests-browser.sh` en verde.
- [x] 4.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-7 a CA-11, con el teclado solo y con dos pestañas;
  con `./components.sh`, los estados de `DeliverableEstimate`.
  - Comprobado el 22/12/2026, con 776 tests en `./tests.sh`, 15 en `./tests-browser.sh` y todos los commits con
    el ámbito `E2-H2.T4`:
    - A mano (guiado con un script de un solo uso), con `./start.sh` y Google Chrome 156 sin interfaz a
      1366 × 768: CA-7, al quitar la 140-109 con 0,2 h no se pide confirmación y el entregable pasa de 60,40 a
      56,00 €; CA-8, vuelve a su sitio, sin horas y a 0,00 €; CA-9, sin órdenes lo dice, importa 0,00 € y admite la
      140-110, también tras recargar; CA-10, con el contenedor matado con `SIGKILL`, al arrancar están la 130-102
      con 0,2 h y no la 140-109; CA-11, con la 140-109 a 25,00 €/h y reiniciando, vuelve a 22,00 €/h si otro
      entregable la conserva y a 25,00 €/h si ninguno. Con el teclado solo, Tab llega a «Quitar» y Enter o Espacio
      quitan. Con dos pestañas, quitar la misma orden y escribir horas en una quitada no dan error. Sin errores en
      la consola.
    - Con `./components.sh`, los estados de `DeliverableEstimate`, sin desplazamiento horizontal.
    - P-1: en verde en local; la integración continua, tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF, RNF o ADR.
    - P-3: una revisión adversarial, PASS; informe en `reports/2026-12-22-adversarial-review-E2-H2.T4.md`. Sus tres
      hallazgos están cerrados.
    - P-4: 4.1 a 4.4 tienen su commit; los arreglos, las notas y el informe, los suyos.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: no hay términos nuevos.
    - N-FUN-1: los scenarios de CA-7 a CA-11 y de dos pestañas del ticket tienen su test. N-FUN-2: CA-7 a CA-11, a
      mano arriba.
    - El «Quitar» de cada fila hace que de unas horas a las de la orden siguiente haya dos Tab. El usuario decidió
      dejarlo así y se ajustó el test de E2-H1 (decisión 5 del diseño).
    - C-UI-1: textos en castellano. C-UI-2: `tests/ui/test_estimate.py` y `test_job_page.py`. C-UI-3: el test de
      `tests/browser` con la columna de «Quitar». C-UI-4: ningún color literal. C-UI-5: los estados no cambian y
      siguen en el catálogo; «Quitar» está en la guía de interfaz, con la aprobación del usuario. C-UI-6: lista de
      revisión manual pasada sobre esos estados.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E2-H2.T4), `/openspec-archive-change` y el pull request de la
  historia.
