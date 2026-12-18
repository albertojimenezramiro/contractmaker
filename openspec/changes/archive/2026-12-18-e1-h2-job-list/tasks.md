# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e1/e1-h2-job-list`, con un pull request al terminar el último
ticket. Las tareas de verificación del final de cada grupo no producen commit salvo que
cambien ficheros.

## 1. E1-H2.T1 · El encargo da su importe total y la fecha de su último PDF

- [x] 1.1 Añadir `format_amount` a `contractmaker/domain/formats.py`, con tests en
  `tests/domain/test_formats.py` (RNF-10): `Decimal("0")` da «0,00 €»;
  `Decimal("1234.56")` da «1.234,56 €»; `Decimal("1234567.8")` da «1.234.567,80 €»;
  `Decimal("0.675")` se rechaza con `ValueError`, sin redondear. Se verifica con
  `./tests.sh` en verde.
- [x] 1.2 Añadir `job_total` a `contractmaker/domain/calculation.py`, con tests en
  `tests/domain/test_calculation.py` (RF-5, ADR-0014): el encargo 20260031, sin
  entregables, da `Decimal("0.00")`, que es `Decimal` y tiene dos decimales. Se verifica
  con `./tests.sh` en verde.
- [x] 1.3 Añadir a `Job` la fecha del último PDF (`last_pdf_date`, solo lectura, vacía
  por defecto), con tests en `tests/domain/test_job.py` (RF-5): un encargo nuevo no la
  tiene; uno construido con el 16/12/2026 la da; no se puede asignar. Y un test común a
  los dos repositorios en `tests/integration/test_job_repository.py` (RF-5): un encargo
  añadido con el 16/12/2026 se lee sin fecha, al obtenerlo y al listarlo. Añadir al
  glosario «Fecha del último PDF», con `last_pdf_date` en código. Se verifica con
  `./tests.sh` en verde.
- [x] 1.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DOM-1, C-DOM-2, C-DOM-3.
  - N-FUN-1 y N-FUN-2: este ticket no cierra ningún criterio; CA-1 se recorre a mano en
    E1-H2.T2.
  - C-DOM-1 a C-DOM-3 (18/12/2026): `test_layers` en verde; importe y formato con
    `Decimal`, sin más redondeo que `round_to_cent`; el dominio no lee el reloj para la
    fecha del último PDF, que recibe al construir el encargo.
  - P-5: el diff no tiene emails ni IBAN.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 2. E1-H2.T2 · La lista de encargos con sus seis datos

- [x] 2.1 Añadir `Amount` y `EmptyState` a `contractmaker/ui/base.py`, con sus estados
  en el docstring y en el catálogo (`Amount`: cero, con miles, negrita; `EmptyState`:
  texto corto, texto largo) y tests en `tests/ui/test_base.py` (RNF-10, RF-6): `Amount`
  con 1234,56 muestra «1.234,56 €» con `AMOUNT_CLASSES`, y en negrita si se pide;
  `EmptyState` muestra su texto en `text-muted`. En la guía de interfaz, la «Primera
  vez» de `Amount` pasa a E1-H2. Se verifica con `./tests.sh` en verde.
- [x] 2.2 Añadir `StatusBadge` a `contractmaker/ui/base.py`, con `STATUS_COLORS`
  («en preparación» en `primary`, «PDF generado» en `positive`) y la plantilla de celda
  generada a partir de ellos, sus estados en el docstring y en el catálogo (en
  preparación, PDF generado) y tests en `tests/ui/test_base.py` (RF-5, RNF-10): cada
  estado muestra su texto en castellano con su color, y la plantilla de celda nombra el
  color de cada estado. Añadir los colores de `StatusBadge` a la guía de interfaz. Se
  verifica con `./tests.sh` en verde.
- [x] 2.3 Llevar `JobList` a las seis columnas («Número», «Cliente», «Proyecto»,
  «Importe total», «Último PDF», «Estado»), con `job_row`, `wrap-cells`, la columna del
  importe con `AMOUNT_CLASSES`, «sin generar» en `text-muted` y `StatusBadge` en la
  celda del estado; los estados «con encargos» y «nombre largo» del catálogo con los
  seis datos; y tests en `tests/ui/test_job_list.py` (RF-5, RNF-10): CA-1; CA-2 con
  20260031, 20260032 y 20270033; el estado en castellano; CA-6; CA-8 con un proyecto de
  150 caracteres entero en su fila; `job_row` de un encargo con el 16/12/2026 da
  «16/12/2026». Ajustar `test_jobs_are_listed_from_the_highest_number_with_their_status`
  a las seis columnas. Se verifica con `./tests.sh` en verde.
- [x] 2.4 Mostrar en `JobList` el `EmptyState` «Todavía no hay encargos. Crea el primero
  con el formulario de arriba.» en el sitio de la tabla cuando no hay encargos, y la
  tabla en cuanto hay uno, con tests en `tests/ui/test_job_list.py` (RF-6): CA-3, con
  el aviso y el formulario en la misma página; CA-4, sin recargar. Se verifica con
  `./tests.sh` en verde.
- [x] 2.5 Fijar la cabecera de la tabla (la regla de CSS en `theme.py`, la clase
  `sticky-header` en `JobList`), con tests en `tests/ui` (RF-5, ADR-0017): la tabla
  tiene la clase y `theme.py` sigue siendo el único sitio con colores; y en
  `tests/ui/test_job_list.py` (RF-5, RNF-6): CA-5, con 500 encargos guardados, la lista
  tiene 500 filas con sus seis datos; CA-7, con dos pestañas, la segunda ve el 20260032
  al volver a abrir la lista. Se verifica con `./tests.sh` en verde.
- [x] 2.6 Medir RNF-6 con los seis datos, como en I0 (500 encargos de prueba, `./start.sh`
  y el navegador sin interfaz con la caché vacía), y anotarlo en
  `docs/prd/mediciones-rnf.md`. Si pasa de 2 segundos, activar el desplazamiento virtual
  de Quasar y volver a medir. Se verifica con la fila nueva de la tabla de RNF-6.
- [x] 2.7 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6, y a mano con
  `./start.sh`: CA-1 a CA-8 de punta a punta, y C-UI-3 y C-UI-6 con `./components.sh` a
  1366 × 768 sobre los estados de `EmptyState`, `StatusBadge`, `Amount` y `JobList`. El
  usuario aprueba las tres piezas base nuevas (C-UI-5).
  - N-FUN-2 (18/12/2026), con `./start.sh`, directorios de datos de prueba y Google
    Chrome 156 sin interfaz a 1366 × 768: CA-3 y CA-4 desde una base vacía, sin recargar;
    CA-1, CA-7 (dos pestañas), CA-2, CA-6 y CA-8 desde el encargo 20260031, con los demás
    creados en la herramienta o cargados con un script; CA-5, con 500 encargos (ver
    `docs/prd/mediciones-rnf.md`), con la cabecera fija al desplazarse hasta el final.
  - C-UI-3 y C-UI-6 (18/12/2026), con `./components.sh` a 1366 × 768 sobre los estados de
    `EmptyState`, `StatusBadge`, `Amount` y `JobList`: sin desplazamiento horizontal, sin
    botones de solo icono, cada estado con su texto y los textos según la guía.
  - P-5: el diff no tiene emails ni IBAN.
  - C-UI-5 (18/12/2026): el usuario aprueba `EmptyState`, `StatusBadge` y `Amount`.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el
  push de la rama.
- En el último ticket (E1-H2.T2), `/openspec-archive-change` y el pull request de la
  historia.
