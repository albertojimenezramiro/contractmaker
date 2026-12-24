# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja
`./tests.sh` en verde. Los tests se escriben antes que el código y se ve que fallan; los de T2 y T3, que no
piden código nuevo, se ven fallar con un cambio temporal en el código que prueban, que no se confirma. Cada
grupo es un ticket, en el orden de implementación de la historia; la historia va en una rama,
`e5/e5-h1-correct-quote`, con un pull request al terminar el último ticket. Las tareas de verificación del
final de cada grupo no producen commit salvo que cambien ficheros.

## 1. E5-H1.T1 · Poner en preparación un encargo con PDF generado

- [x] 1.1 Añadir `OpenJobs.reopen` (design, decisión 1). Tests en `tests/integration/test_open_jobs.py`
  (RF-40, RF-7): deja el encargo «en preparación», con su último PDF, también leído con un repositorio nuevo, y
  el fichero sin cambios; si guardar falla, con cualquier excepción, sigue bloqueado y con su PDF para otra
  pestaña y en disco, y se puede reintentar; desde una segunda pestaña, sobre un encargo ya reabierto, no hace
  nada ni deshace cambios (C-APP-2). En `tests/integration/test_durability.py`, `SIGKILL` después de reabrir
  (RNF-7). Se verifica con `./tests.sh` en verde.
- [x] 1.2 Hacer que `Notice` admita un botón (decisión 2). Tests en `tests/ui/test_base.py` (RF-40): con
  botón, lo muestra y hace su acción; sin él, no hay ninguno. Añadir el estado «con botón» a su docstring y al
  catálogo de estados. Se verifica con `./tests.sh` en verde.
- [x] 1.3 Añadir `PdfGeneratedNotice` y ponerlo en `JobPage`, con el texto nuevo, el botón y el aviso de que no
  se ha podido guardar (decisión 3). Tests en `tests/ui` (RF-7, RF-40, RF-5, RNF-7, RNF-10): los scenarios de
  `jobs` de CA-1, CA-2, CA-3, CA-5 y CA-14. Cambiar los tests que esperan el texto anterior o ninguna acción en
  la página bloqueada, y en `tests/browser/test_browser.py`, la prueba de teclado y ratón, que no pulsa el
  botón, y una nueva que lo pulsa y escribe en un campo ya editable. Añadir los estados del componente a su
  docstring y al catálogo de estados. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 1.4 Con la aprobación del usuario, poner en `docs/interfaz.md` el botón de `Notice` y el componente
  nuevo, y quitar del README de E5 las notas del bloqueo y del aviso (condición propia). Se verifica con
  `./tests.sh` en verde.
- [x] 1.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-APP-1, C-APP-2, C-UI-1 a C-UI-6 y la condición propia
  (1.4). A mano, con `./start.sh` y Chrome a 1366 × 768, lo que no cubra `tests/browser` de CA-1 a CA-5 y
  CA-14.
  - Comprobado el 24/12/2026, con 1161 tests en `./tests.sh`, 25 en `./tests-browser.sh` y todos los
    commits con el ámbito `E5-H1.T1`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-24-adversarial-review-E5-H1.T1.md`. Los tres Minor están corregidos
      (`d6a9222`, `d59e0fc`, `adc204d`).
    - P-4: cada tarea tiene su commit (1.1 `cbffeb4`, 1.2 `ccb013a`, 1.3 `16ed3a4` y 1.4 `adc204d`).
    - P-5: en el diff, ni emails, ni IBAN ni firmas. P-6: sin términos nuevos del dominio.
    - N-FUN-1: CA-1 a CA-5 y CA-14 tienen scenario y test.
    - N-FUN-2: recorridos CA-1, CA-3, CA-5 y CA-14 contra la herramienta arrancada con `./start.sh`,
      a 1366 × 768, con datos temporales. El agente la manejó con un script de Playwright y su
      Chromium, no con Chrome. CA-2 lo cubren `tests/ui` y `tests/browser`, y CA-4,
      `test_durability.py`.
    - C-APP-1: `tests/domain/test_layers.py` pasa. C-APP-2: `test_a_second_tab_reopening_undoes_nothing`.
    - C-UI-1: textos en castellano y fecha «dd/mm/aaaa». C-UI-2: el componente nuevo tiene tests con
      `user`. C-UI-3: sin desplazamiento horizontal. C-UI-4: sin colores fuera del tema. C-UI-5:
      estados en el docstring y en el catálogo.
    - C-UI-6: el agente miró en capturas los estados del catálogo que toca el ticket: cada botón
      tiene texto, ningún estado se comunica solo con el color y no hay desplazamiento horizontal. El
      botón principal sobre la franja ocre se distingue más por el tono que por la luminosidad; su
      texto se lee bien.
    - Condición propia: hecha en `adc204d`.

## 2. E5-H1.T2 · Generar de nuevo el contrato corregido

- [x] 2.1 Tests en `tests/ui/test_contract_correction.py` (RF-31, RF-29, RF-40): desde la página, CA-6 y CA-7,
  con el reloj fijado, mirando el `Contract` compuesto, su texto, el fichero y la lista. Se verifica con
  `./tests.sh` en verde.
- [x] 2.2 Tests en el mismo fichero (RF-23): las tres filas de CA-8 y las seis combinaciones de CA-9,
  comparando todo el contenido del directorio de salida, nombres y bytes, y también el del fichero movido. Se
  verifica con `./tests.sh` en verde.
- [x] 2.3 Tests en el mismo fichero (RF-22, RF-23, RF-40): las dos causas de CA-10, con el aviso, el PDF
  anterior sin cambios, las correcciones guardadas y la fecha del último PDF. Se verifica con `./tests.sh` en
  verde.
- [x] 2.4 Con la aprobación del usuario, quitar del README de E5 la nota sobre el nombre del fichero
  (condición propia). Se verifica con `./tests.sh` en verde.
- [x] 2.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (el recorrido a mano es el de 3.4), C-APP-1, C-APP-2 y la
  condición propia (2.4).
  - Comprobado el 24/12/2026, con `main` traída a la rama (`53b538f`), 1179 tests en `./tests.sh` y todos
    los commits del ticket con el ámbito `E5-H1.T2`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-24-adversarial-review-E5-H1.T2.md`. El único Minor está corregido (`009e946`).
    - P-4: cada tarea tiene su commit (2.1 `1392277`, 2.2 `cd4d13b`, 2.3 `3173064` y 2.4 `d8ea3ee`).
    - P-5: en el diff, ni emails, ni IBAN ni firmas. P-6: sin términos nuevos del dominio.
    - N-FUN-1: CA-6 a CA-10 tienen scenario y test.
    - N-FUN-2: el ticket no tiene capa de interfaz; el recorrido a mano es el de 3.4.
    - C-APP-1: `tests/domain/test_layers.py` pasa. C-APP-2: el ticket no añade operaciones a `OpenJobs`.
    - La verificación no encontró nada crítico; `d7e6780` reúne los pasos que repetían los tests de la épica.
    - Condición propia: hecha en `d8ea3ee`.
    - La verificación no encontró nada crítico; `6b2cab7` afina una comprobación de CA-9.

## 3. E5-H1.T3 · Corregir un encargo después de cambiar los ficheros del diseñador

- [x] 3.1 Tests en `tests/ui/test_contract_correction.py` (RF-39): CA-11, con la comprobación de que un encargo
  nuevo sí toma los 25 €/h, y CA-12, quitando la 140-110 también de las órdenes habituales (decisión 4). Se
  verifica con `./tests.sh` en verde.
- [x] 3.2 Tests en el mismo fichero (RF-33, RF-39): CA-13, con un directorio de configuración propio con su
  `disenador.toml` y una `firma.png` válida generada en el test. Se verifica con `./tests.sh` en verde.
- [x] 3.3 Con E3-H3 ya en `main` y traída con un merge, añadir `tests/ui/test_e5_journey.py`, que recorre el
  «Terminada cuando» de E5 (N-FUN-3; RF-7, RF-23, RF-31, RF-39, RF-40): desde la pantalla de inicio, un
  encargo completo se genera y queda bloqueado; se abre desde la lista, se pone en preparación, se cambian unas
  horas y se genera de nuevo, el PDF se sustituye, y con la tarifa cambiada en el catálogo el encargo no varía;
  termina comparando con lo leído con un repositorio nuevo. Se verifica con `./tests.sh` en verde.
- [x] 3.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, N-FUN-3, C-APP-1, C-APP-2. A mano, con `./start.sh`,
  CA-6 a CA-13, abriendo los PDF.
  - Comprobado el 24/12/2026, con `main` y E3-H3 traídas a la rama (`13fb61d`), 1321 tests en `./tests.sh`,
    25 en `./tests-browser.sh` y todos los commits del ticket con el ámbito `E5-H1.T3`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-24-adversarial-review-E5-H1.T3.md`. Su Minor está corregido en `a5c9650`, con 1321
      tests en `./tests.sh`.
    - P-4: cada tarea tiene su commit (3.1 `be32173`, 3.2 `bf26314`, 3.3 `46481df` y la 3.4 el de esta
      nota).
    - P-5: en el diff, solo emails e IBAN de ejemplo, y la firma de los tests es una imagen generada.
      P-6: sin términos nuevos del dominio.
    - N-FUN-1: CA-11 a CA-13 tienen scenario y test.
    - N-FUN-2: CA-6 a CA-13 recorridos contra la herramienta arrancada con `./start.sh`, con datos
      temporales y sin errores en la consola. El agente la manejó con un script de Playwright y su
      Chromium a 1366 × 768, y leyó los PDF con `pdftotext`. Los encargos de referencia se sembraron con
      los tipos del catálogo de ejemplo; las fechas fueron las del día (24/12/2026) y no las de los
      criterios, así que para CA-10 el comienzo se puso en el 01/12/2026. Para CA-11 a CA-13 se reinició
      una vez con la tarifa, las bajas del catálogo y el IBAN cambiados a la vez, sobre un mismo encargo.
    - N-FUN-3: `tests/ui/test_e5_journey.py`, visto fallar con un cambio temporal que daba al encargo las
      tarifas actuales del catálogo. Arranca la herramienta dos veces, porque el catálogo solo se lee al
      arrancar.
    - C-APP-1: `tests/domain/test_layers.py` pasa. C-APP-2: el ticket no añade operaciones a `OpenJobs`.
    - La verificación no encontró nada crítico; `d7e6780` reúne los pasos que repetían los tests de la épica.

## Workflow follow-up

- Tras cada grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- Tras el último: `/openspec-archive-change` y el pull request de la historia.
