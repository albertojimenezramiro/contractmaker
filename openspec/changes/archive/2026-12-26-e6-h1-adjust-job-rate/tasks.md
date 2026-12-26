# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja
`./tests.sh` en verde. Los tests se escriben antes que el código y se ve que fallan. Cada grupo es un
ticket, en el orden de implementación de la historia, que va en la rama `e6/e6-h1-adjust-job-rate`. Las
tareas de verificación no producen commit salvo que cambien ficheros.

## 1. E6-H1.T1 · La tarifa pactada en el encargo

- [x] 1.1 Añadir `Job.set_rate(code, rate)` (design, decisión 1). Tests en `tests/domain/test_job.py`: cambia en
  todos los entregables sin tocar horas ni orden; no cambia otro encargo; lo que entra después la toma y al salir
  de todo el encargo se olvida; -1 y 22,505 se rechazan; una tarifa que solo cabe sin urgencia se rechaza y no
  cambia nada; con «PDF generado» se rechaza; una orden que el encargo no tiene. Se verifica con esos tests en
  verde.
- [x] 1.2 Añadir `parse_rate` y `format_rate_field` a `domain/formats.py` (design, decisión 3). Tests en
  `tests/domain/test_formats.py` con `22,50`, `0`, `30`, el vacío, `-1`, `22,505`, `abc` y `22.5`, y una tarifa de
  4 cifras que se vuelve a leer. Se verifica con esos tests en verde.
- [x] 1.3 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1, C-DOM-2 y C-DOM-3.
  - `./tests.sh` sobre `dbbbf0c`: 1471 en verde (25/12/2026), con las pruebas de humo y las comprobaciones de la
    imagen. Los tests de `set_rate`, `parse_rate` y `format_rate_field` se vieron fallar antes del código.
  - DoD: P-2, P-4 a P-6 y C-DOM-1 a C-DOM-3 cumplen. N-FUN-1 no aplica todavía: el ticket no cierra ningún criterio.
    N-FUN-2 queda para el final de la historia. P-1 se mira en la integración continua tras el push, y P-3 es el
    informe de la revisión adversarial, en `reports/`.

## 2. E6-H1.T2 · Cambiar la tarifa en la página

- [x] 2.1 Con la aprobación del usuario, escribir en la guía de interfaz la pieza `RateField` y el patrón de la
  tarifa (design, decisión 4), y añadir la pieza a `ui/base.py`, con sus estados en el catálogo. Test en
  `tests/ui/test_base.py`. Se verifica con ese test y el del catálogo de estados en verde. Sin la aprobación,
  parar.
- [x] 2.2 Usar `RateField` en `EstimateLineRow`: guardar al salir, errores, y poner al día todas las filas e
  importes sin repintar (design, decisiones 1 y 5). Tests en `tests/ui/test_estimate.py` con los scenarios de
  `estimates` de «Cambiar la tarifa de una orden en un encargo» y «Solo tarifas válidas», y pasar a tres Tab el
  test de teclado de `tests/browser`. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 2.3 Tests en `tests/ui` con los scenarios de `estimates` de la tarifa que se conserva y se olvida (con el
  catálogo cambiado y la herramienta reiniciada) y el de `jobs` de la ventana atrasada, con dos ventanas. Se
  verifica con esos tests en verde.
- [x] 2.4 Test en `tests/integration/test_durability.py` con el scenario «Cierre forzado después de cambiar una
  tarifa» (`job-storage`). Se verifica con ese test en verde.
- [x] 2.5 Test en `tests/browser` de que la página, con un error de tarifa a la vista, no se desplaza en horizontal
  a 1366 × 768. Se verifica con `./tests-browser.sh` en verde.
- [x] 2.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6.
  - `./tests.sh` sobre `a3d5a78`: 1496 en verde (26/12/2026), con las pruebas de humo y las comprobaciones de la
    imagen; `./tests-browser.sh`: 29 en verde.
  - El test de 2.5 destapó un fallo: la fila ponía el texto de cada campo después de crearlo y, al cargar la página,
    ese texto podía pisar lo que se empezaba a escribir, sin aviso. El test fallaba 6 de 8 veces; con la corrección
    (`c352785`) pasa 8 de 8.
  - N-FUN-2 (26/12/2026): CA-1 a CA-8 y CA-13 recorridos en la aplicación arrancada con `./start.sh`, con datos
    temporales y un navegador real a 1366 × 768 manejado con un guion de Playwright, que no queda en el repositorio.
    Para CA-13 se paró con `docker kill`; para CA-3 se arrancó de nuevo con la 140-100 a 25 €/h en el catálogo. Todos
    dan los valores de la historia.
  - C-UI-6 y C-UI-3 (26/12/2026): la lista de la guía (§7), sobre los estados de `RateField`, los de `HoursField`
    «vacías» y «con horas» y los de `DeliverableEstimate` «con horas», «sin horas» y «solo lectura», con capturas a
    1366 × 768. Cumple.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6 cumplen. P-1 se mira en la integración continua tras el
    push, y P-3 es el informe de la revisión adversarial, en `reports/`.

## 3. E6-H1.T3 · La tarifa al generar y con el PDF generado

- [x] 3.1 Apuntar cada campo de tarifa en `PageFields` con su corrección (design, decisión 6). Tests en
  `tests/ui/test_contract_generation.py` con los scenarios de `contracts` «Una tarifa no válida en pantalla impide
  generar». Se verifica con esos tests en verde.
- [x] 3.2 Tests de la tarifa con «PDF generado» (`jobs`, en `tests/ui`, con solo lectura, vuelta a preparación y
  dos ventanas), y del contrato con la tarifa pactada (`contracts`, en `tests/integration/test_contract_pdf.py`),
  con el código que falte. Se verifica con esos tests en verde.
- [x] 3.3 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6.
  - `./tests.sh` sobre `3603ff6`: 1520 en verde (26/12/2026), con las pruebas de humo y las comprobaciones de la
    imagen; `./tests-browser.sh`: 29 en verde. Después solo cambian dos docstrings.
  - Los tests de 3.1 se vieron fallar antes del código. Los de 3.2 pasaron sin código nuevo, porque el solo lectura
    venía de E6-H1.T2; quitando `unless_locked()` de `_leave_rate`, los de la ventana atrasada fallan.
  - N-FUN-2 (26/12/2026): CA-9 a CA-12 recorridos en la aplicación arrancada con `./start.sh`, con datos temporales y
    un navegador real a 1366 × 768 manejado con un guion de Playwright, que no queda en el repositorio. El PDF se leyó
    con `pdftotext`. Todos dan los valores de la historia.
  - C-UI-6 y C-UI-3 (26/12/2026): la lista de la guía (§7), sobre capturas de ese recorrido con la tarifa no válida,
    el aviso y el encargo en solo lectura. Cumple.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6 cumplen. P-1 se mira en la integración continua tras el
    push, y P-3 es el informe de la revisión adversarial, en `reports/`.

## Workflow follow-up

- Revisión adversarial al cerrar cada ticket; en el último, archivar el cambio y abrir el pull request.
