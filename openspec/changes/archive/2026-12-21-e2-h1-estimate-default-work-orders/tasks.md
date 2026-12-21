# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e2/e2-h1-estimate-default-work-orders`, con un pull request al
terminar el último ticket. Las tareas de verificación del final de cada grupo no producen
commit salvo que cambien ficheros.

## 1. E2-H1.T1 · Las órdenes de un entregable y sus importes

- [x] 1.1 Hacer que `format_amount` escriba el -0 como «0,00 €» y dé `ValueError` con un
  importe infinito, que no es un número o que no cabe al redondear (design, decisión 5).
  Tests en `tests/domain/test_formats.py` (RNF-10, ADR-0012): los dos scenarios nuevos de
  `calculations` y que los tres anteriores siguen igual. Se verifica con `./tests.sh` en
  verde.
- [x] 1.2 Hacer que `DeliverableType.default_work_orders` dé las órdenes habituales
  completas, que pone el cargador a partir de los códigos (decisión 3), y ajustar los
  tipos de prueba de los tests y de `dev/component_catalog.py`. Tests en
  `tests/integration/test_configuration.py` (RF-41, RF-33, ADR-0009): con el catálogo de
  ejemplo, cada uno de los 8 tipos tiene de la 140-100 a la 140-111 con su descripción y su
  tarifa; con un catálogo propio, las del tipo son las del fichero; los errores de una
  orden habitual que no existe o repetida no cambian. Se verifica con `./tests.sh` en verde.
- [x] 1.3 Añadir `EstimateLine` y, en `Deliverable`, `estimate_lines`, `amount()` y
  `has_hours`; hacer que `add_deliverable` traiga las órdenes habituales sin horas,
  ordenadas por código, y que `calculation.py` importe `Job` solo para las anotaciones
  (decisiones 2 y 4). Tests en `tests/domain/test_job.py` y
  `tests/domain/test_calculation.py` (RF-41, RF-15, RF-17): las 12 órdenes de la 140-100 a
  la 140-111, sin horas y con 0,00 €; un tipo con la 140-110 y la 140-100 las da por
  código; un tipo sin órdenes da un entregable sin órdenes y 0,00 €; los cuatro scenarios
  de «Importe de un entregable» (`calculations`), con 14,86 € y 117,60 €. Se verifica con
  `./tests.sh` en verde.
- [x] 1.4 Fijar en el encargo la descripción y la tarifa de cada orden (decisión 2). Tests
  en `tests/domain/test_job.py` (RF-39): un segundo entregable toma el `WorkOrder` que ya
  tiene el encargo aunque el tipo traiga otra tarifa; otro encargo toma la del tipo; al
  quitar el único entregable que la tenía, el siguiente toma la del tipo; el constructor
  rechaza dos líneas de la misma orden con distinta tarifa. Se verifica con `./tests.sh`
  en verde.
- [x] 1.5 Añadir `Job.set_hours` y `UnknownWorkOrderError` (decisión 2). Tests en
  `tests/domain/test_job.py` (RF-14, RF-41, RF-40): cambia las horas de esa orden de ese
  entregable y de ningún otro, también entre dos entregables del mismo tipo (CA-11); 0
  deja la orden sin horas; `0,333` y -1 dan `InvalidQuantityError` y conservan las horas
  anteriores; un entregable quitado da `UnknownDeliverableError`, y una orden que no tiene,
  `UnknownWorkOrderError`; con «PDF generado» no se cambian. Se verifica con `./tests.sh`
  en verde.
- [x] 1.6 Añadir `parse_hours`, `format_hours` e `InvalidHoursError` (decisión 6). Tests en
  `tests/domain/test_formats.py` (RF-14, RNF-10): «0,7», «8», «0,25» y « 8 » se leen; vacío
  y solo espacios son 0; `0,333`, `-1`, `abc`, `0.5`, «1.000» y «,5» se rechazan con el
  mensaje en castellano; unas horas demasiado grandes, con el de `validate_quantity`; 8,
  0,7, 0,25 y 0 se escriben «8», «0,7», «0,25» y vacío. Se verifica con `./tests.sh` en
  verde.
- [x] 1.7 Quitar del README de E2 las dos notas «Pendiente de E1-H2», que resuelven las
  decisiones 4 y 5, y cambiar la nota «Pendiente de E2» del README de E5 para decir que las
  órdenes ya se fijan en el encargo desde E2-H1, con el texto que apruebe el usuario. Se
  verifica leyendo los dos README.
- [x] 1.8 Rechazar unas horas cuyo importe no se puede calcular (design, decisión 2; hallazgo
  R-1 de la revisión adversarial de E2-H1.T1). Hacer que `work_order_amount` dé
  `InvalidQuantityError` en lugar de `InvalidOperation`, y también cuando el producto no es
  exacto; añadir `sum_amounts` en `calculation.py` para la suma de un entregable, que usa
  `Deliverable.amount()`; y hacer que `Job.set_hours` calcule con las horas nuevas antes de
  cambiar nada. Tests en `tests/domain/test_calculation.py` y `tests/domain/test_job.py`
  (RF-14, RF-15, RF-17, RNF-3, ADR-0012): los tres scenarios nuevos de «Importe de un
  entregable» (`calculations`); con `set_hours`, un 1 seguido de 25 ceros de horas a 22,00 €/h
  da `InvalidQuantityError` y la orden conserva sus horas y su importe, y el entregable el
  suyo; con la suma que no cabe, la segunda orden se rechaza y la primera conserva sus horas;
  el mismo número de horas a 7,00 €/h sí se acepta. Se verifica con `./tests.sh` en verde.
- [x] 1.9 Ordenar las órdenes de un entregable por su lugar en el catálogo (design,
  decisiones 1, 2 y 3; decisión del usuario sobre el hallazgo R-2 de la revisión adversarial
  de E2-H1.T1, que sustituye lo de «ordenadas por código» de la tarea 1.3). Añadir `position`
  a `WorkOrder`, que pone el cargador contando desde 1 todas las órdenes del fichero,
  categoría tras categoría; hacer que `Deliverable` ordene sus líneas por `(position, code)`;
  y ajustar los tests que construyen un `WorkOrder`. Tests en
  `tests/integration/test_configuration.py` y `tests/domain/test_job.py` (RF-41, RF-33,
  RF-39, ADR-0009): con el catálogo de ejemplo, de la 140-100 a la 140-111 tienen las
  posiciones de 1 a 12; con un catálogo propio, las posiciones siguen el fichero; con la
  140-102 antes que la 140-101 en el catálogo, un entregable las da en ese orden; el orden de
  `ordenes_habituales` del tipo no cuenta; dos órdenes con la misma posición van por código;
  un segundo entregable conserva la posición ya fijada aunque el catálogo haya movido la
  orden. Se verifica con `./tests.sh` en verde.
- [x] 1.10 Poner al día el lugar de una orden al añadir un entregable (design, decisión 2;
  hallazgo AR-3 de la segunda revisión adversarial de E2-H1.T1, decidido por el usuario).
  En `Job.add_deliverable`, si el encargo ya tiene una orden con otro lugar, ponerle el del
  catálogo actual en todos sus entregables, sin tocar su descripción, su tarifa ni sus
  horas. Tests en `tests/domain/test_job.py` (RF-39, RF-41): con la 140-103 fijada en el
  lugar 3 y el catálogo con la 140-104 en el 4 y la 140-103 en el 5, el entregable nuevo da
  la 140-104 y después la 140-103, igual que otro encargo; el entregable que ya estaba se
  reordena con sus horas intactas; la descripción y la tarifa fijadas no cambian; el
  límite conocido: una orden que el tipo nuevo no trae conserva su lugar. Se verifica con
  `./tests.sh` en verde.
- [x] 1.11 Hacer que `Deliverable` rechace dos líneas con el mismo código, con `ValueError`
  (hallazgo AR-4 de la segunda revisión; RF-14). Test en `tests/domain/test_job.py` (RF-14)
  con dos líneas de la 140-110 y con la misma orden en dos entregables, que sí vale. Se
  verifica con `./tests.sh` en verde.
- [x] 1.12 Hacer que `sum_amounts` no pierda un céntimo en silencio con importes negativos,
  sumando con la trampa `Inexact` (hallazgo AR-5 de la segunda revisión; RNF-3, ADR-0012).
  Test en `tests/domain/test_calculation.py` con `99999999999999999999999999.99`, `0.02` y
  `-1.00`, que da `InvalidQuantityError`. Se verifica con `./tests.sh` en verde.
- [x] 1.13 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1 a
  C-DOM-3 y la condición propia del ticket (las notas de E1-H2 resueltas en el design y
  quitadas del README de E2).
  - Comprobado el 21/12/2026, con 605 tests en `./tests.sh` y todos los commits con el ámbito
    `E2-H1.T1`:
    - P-2: `tests/domain/test_test_citations.py` pasa; todos los tests nuevos citan su RF,
      RNF o ADR.
    - P-3: tres revisiones adversariales, con veredictos PASS WITH GAPS, PASS y PASS; informe
      en `reports/2026-12-21-adversarial-review-E2-H1.T1.md`. Los siete hallazgos (AR-1 a
      AR-7, un Major y seis Minor o dudas) están corregidos o decididos por el usuario. Los
      de la tercera (AR-6 y AR-7) se resolvieron con documentación: RF-39 del PRD, el diseño
      y el glosario.
    - P-4: cada tarea tiene su commit; las cuatro tareas añadidas (1.8 a 1.12) van antes de
      esta.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: `EstimateLine` y `estimate_lines` ya estaban en el glosario, y `position` se
      añadió el 21/12/2026 como «Lugar en el catálogo», con la aprobación del usuario.
    - C-DOM-1: `test_layers` pasa. C-DOM-2: ningún `quantize`, `round` ni `ROUND_*` fuera de
      `calculation.py`. C-DOM-3: ningún reloj en el dominio de este ticket.
    - Condición propia: las dos notas «Pendiente de E1-H2» ya no están en el README de E2.
    - N-FUN-1: los scenarios de `calculations` y los de dominio de `estimates` tienen su test;
      los de interfaz y de guardado son de T2 a T5. N-FUN-2: al terminar la historia.
    - P-1: la integración continua pasó tras el push (`checks` y `browser`, 21/12/2026).

## 2. E2-H1.T2 · Guardar las órdenes y sus horas

- [x] 2.1 Escribir con `/arch-decisions:make-decision` el ADR de las claves foráneas
  comprobadas (design, decisión 7), y añadirlo al mapa de decisiones cuando el usuario lo
  acepte. Se verifica con el ADR aceptado y enlazado desde `docs/architecture/decisions.md`.
  - Hecho el 21/12/2026, antes de implementar la historia: ADR-0022 (D-18), aceptado por
    el usuario con la opción A, el índice en `estimate_lines (contract_number, code)` y la
    violación como error de programación.
- [x] 2.2 Activar `PRAGMA foreign_keys` al abrir la conexión, antes de migrar (decisión 7).
  Tests en `tests/integration/test_job_repository.py` y
  `tests/integration/test_migrations.py` (RNF-7, ADR-0016): la conexión lo tiene activo;
  insertar un entregable de un encargo que no existe da un error de clave foránea; las
  migraciones de una base de datos nueva y de una en la versión 1 siguen pasando; una
  violación llega como `IntegrityError` y no como `JobNotSavedError` (ADR-0022, ADR-0018).
  Se verifica con `./tests.sh` en verde.
- [x] 2.3 Añadir la migración 5, con `job_work_orders` (con su `position`), `estimate_lines`
  y el índice de su referencia a `job_work_orders` (decisión 7, ADR-0022).
  Tests en `tests/integration/test_migrations.py` (RF-4, ADR-0016): un directorio nuevo
  queda en la versión 5; una base de datos en la versión 4 con el 20260025, un entregable
  con nota y un documento se copia, pasa a la 5, conserva sus datos sin órdenes y
  `PRAGMA foreign_key_check` no da nada. Se verifica con `./tests.sh` en verde.
- [x] 2.4 Guardar y leer las órdenes fijadas y las líneas en los dos repositorios, en la
  misma transacción y en el orden de la decisión 7, y copiar las líneas en el repositorio
  en memoria. Tests en `tests/integration/test_job_repository.py` (RF-4, RF-14, RF-39,
  RF-41, RNF-7, ADR-0012, ADR-0018): comunes a los dos, con `get` y con `list_jobs`, las
  órdenes de cada entregable, en el orden del catálogo, con su descripción, su tarifa, su
  lugar en el catálogo y sus horas, 0,33 y 22,50 exactos, y sin moverse si el catálogo se
  reordena después; dos entregables del mismo tipo con horas distintas; quitar el primero de tres
  y volver a guardar no mueve horas; unas horas cambiadas sin guardar no quedan; un
  encargo con «PDF generado» y horas se lee entero. Solo en SQLite: un fallo a mitad del
  guardado deja las horas anteriores y llega como `JobNotSavedError`; unas horas de un
  entregable o de una orden fijada que no existen se rechazan. Se verifica con `./tests.sh`
  en verde.
- [x] 2.5 Añadir a `tests/integration/test_durability.py` el cierre forzado después de poner
  8 horas en la 140-110 con `OpenJobs` (RNF-7, RF-14, ADR-0016; CA-12). Se comprueba que el
  test falla si el proceso no llama a `save`. Se verifica con `./tests.sh` en verde.
- [x] 2.6 Poner al día el modelo de datos del `README.md` (§3): `job_work_orders` guarda
  el `WorkOrder` fijado en el encargo, en lugar de una clase `JobWorkOrder`; están
  implementadas las dos tablas (versión 5); las claves foráneas se comprueban. Quitar del
  README de E2 las dos notas «Pendiente de E1-H4». Se verifica comparando el diagrama y las
  tablas de atributos con `PRAGMA table_info` de una base de datos nueva y pintando el
  diagrama.
- [x] 2.7 Medir la lista con 500 encargos de 10 entregables con 12 órdenes, en Chrome y
  como las mediciones anteriores, y añadir la fila a RNF-6 en `docs/prd/mediciones-rnf.md`.
  Se verifica con un resultado de 2 segundos o menos; si no cumple, se para y se aplica lo
  que dice ADR-0016.
- [x] 2.8 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DAT-1,
  C-DAT-2 y la condición propia del ticket (la decisión de las claves foráneas y las notas
  de E1-H4 quitadas del README de E2). A mano, con `./start.sh`, abrir una copia de un
  directorio de datos en la versión 4 y comprobar la copia previa y los encargos.
  - Comprobado el 21/12/2026, con 638 tests en `./tests.sh` y todos los commits con el ámbito
    `E2-H1.T2`:
    - A mano: un directorio de datos escrito con el código de `main` (versión 4: dos encargos,
      uno con un entregable con nota y un documento), copiado y abierto con `./start.sh` y Chrome
      a 1366 × 768. Queda `contractmaker-v4-<fecha>.sqlite3` junto a la base de datos, que pasa a
      la versión 5; la lista y las páginas de los dos encargos muestran sus datos, el entregable con
      su nota y el documento; `job_work_orders` y `estimate_lines` están vacías y
      `PRAGMA foreign_key_check` no da nada.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF, RNF o ADR.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-21-adversarial-review-E2-H1.T2.md`. Sus dos hallazgos (AR-1, un Major, y
      AR-2, un Minor) están corregidos con la aprobación del usuario.
    - P-4: cada tarea tiene su commit; el ADR-0022 (2.1) se hizo antes de implementar la
      historia, con el ámbito `E2-H1.T2`.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: `job_work_orders`, `estimate_lines` y `position` ya están en el glosario.
    - C-DAT-1: la migración 5 es nueva, sin editar ninguna anterior, y su test migra desde la
      versión 4 y comprueba la copia previa. C-DAT-2: los tests de órdenes y horas del repositorio
      pasan con la memoria y con SQLite; lo que solo es de SQLite (claves foráneas, texto guardado,
      fallos a mitad) lo es por su naturaleza.
    - Condición propia: ADR-0022 aceptado y enlazado desde `docs/architecture/decisions.md`, y las
      dos notas «Pendiente de E1-H4» quitadas del README de E2.
    - RNF-6: 1,1 s con 500 encargos de 10 entregables con 12 órdenes (umbral, 2 s); el total sigue
      en 0,00 € hasta E2-H3, que repite la medición.
    - N-FUN-1: los scenarios de `job-storage` de T2 tienen su test; los de dos pestañas son de T4.
      N-FUN-2: al terminar la historia.
    - P-1: la integración continua pasó tras el push (`checks` y `browser`, 21/12/2026).

## 3. E2-H1.T3 · Ver las órdenes de cada entregable

- [x] 3.1 Añadir `DeliverableEstimate` y `EstimateLineRow` en `ui/estimate.py`, con las
  horas como texto (design, decisión 8), sus estados en el docstring y en el catálogo de
  estados. Tests en `tests/ui/test_estimate.py` (RF-21, RF-35, RNF-10): cada orden con su
  código, descripción, horas, tarifa «7,00 €/h» e importe; el importe del entregable; sin
  órdenes, lo dice; ningún campo en los importes ni en las tarifas. Añadir los dos
  componentes a la guía de interfaz (§4) y, en «Tablas» (§5), la rejilla con un componente
  por fila, con la aprobación del usuario. Se verifica con `./tests.sh` en verde.
- [x] 3.2 Ponerlo en `DeliverableList`, debajo de cada entregable (decisión 8), y poner al
  día los estados «con entregables» y «con datos» del catálogo. Tests en
  `tests/ui/test_job_page.py`, leyendo la base de datos (RF-41, RF-21, RF-35, RNF-7,
  ADR-0018): CA-1, también al volver a abrir; CA-2 y el orden del catálogo, con un catálogo
  propio; CA-7, con las horas de la «Perspectiva baño 4K»; CA-10; un entregable guardado
  sin órdenes lo dice. Se verifica con `./tests.sh` en verde.
- [x] 3.3 Añadir al test de `tests/browser` sin desplazamiento horizontal un encargo con un
  entregable con sus 12 órdenes (RNF-9, C-UI-3). Se verifica con `./tests-browser.sh` en
  verde.
- [x] 3.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-1, CA-2, CA-7 y CA-10; con `./components.sh`, los
  estados de `DeliverableEstimate`, `DeliverableList` y `JobPage`.
  - Comprobado el 21/12/2026, con 657 tests en `./tests.sh`, 6 en `./tests-browser.sh` y todos
    los commits con el ámbito `E2-H1.T3`:
    - A mano, con `./start.sh` y Chrome a 1366 × 768 y un catálogo propio (la planta con corte
      superior con la 140-110 y la 140-100): CA-1, un entregable nuevo trae las 12 órdenes, en
      orden, sin horas y a 0,00 €, y quedan guardadas y se ven al volver a abrir; CA-2, la planta
      con corte superior trae solo la 140-100 y la 140-110; CA-7, con las horas de la «Perspectiva
      baño 4K» la 140-110 muestra «8 h», «7,00 €/h» y «56,00 €» y el entregable 117,60 €; CA-10,
      los únicos campos de la página son los de los datos, la nota, el tipo de entregable y las
      casillas de la documentación. Un entregable guardado antes de las órdenes dice «Este entregable
      no tiene órdenes de trabajo.» y sale a 0,00 €. No hay desplazamiento horizontal. El importe del
      entregable queda bajo la columna «Importe» (AR-3).
    - Con `./components.sh` se miraron los estados de `DeliverableEstimate` y de `DeliverableList`; los
      de `JobPage` los abre `test_every_state_of_the_catalog_opens`. `EstimateLineRow` no tiene
      estados propios: son los de las filas de `DeliverableEstimate` (guía de interfaz, §4).
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF, RNF o ADR.
    - P-3: dos revisiones adversariales, FAIL por un Blocker y PASS; informe en
      `reports/2026-12-21-adversarial-review-E2-H1.T3.md`. Sus cuatro hallazgos (AR-1, un Blocker;
      AR-2, un Major, y AR-3 y AR-4, dos Minor) están corregidos con la aprobación del usuario.
    - P-4: cada tarea tiene su commit; las tres correcciones de la revisión llevan el suyo.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: «Importe» y «Tarifa» están en el glosario, y «Código», «Descripción» y «Horas» son los
      nombres corrientes de las columnas, no términos nuevos del dominio; en el código,
      `EstimateLine`, `estimate_lines` y `position` ya estaban.
    - C-UI-1: textos en castellano, importes como «56,00 €», tarifas como «7,00 €/h» y horas con
      coma. C-UI-2: `tests/ui/test_estimate.py` y los de `test_job_page.py`. C-UI-3: el test de
      `tests/browser`. C-UI-4: ningún color literal. C-UI-5: los estados están en el catálogo y el
      test que los compara pasa. C-UI-6: lista de revisión manual pasada sobre esos estados.
    - N-FUN-1: los scenarios de interfaz de `estimates` que cierra T3 tienen su test; los de escribir
      horas son de T4 y el de confirmar, de T5. N-FUN-2: CA-1, CA-2, CA-7 y CA-10, a mano arriba.
    - P-1: la integración continua tras el push.

## 4. E2-H1.T4 · Escribir las horas

- [x] 4.1 Añadir la pieza base `HoursField` (decisión 9), con sus estados en el docstring y
  en el catálogo de estados. Tests en `tests/ui/test_base.py` (RF-14, RNF-10): al salir del
  campo llama a `on_commit`; muestra y quita el error debajo; conserva lo escrito. Añadirla
  a la guía de interfaz (§4), con la aprobación del usuario. Se verifica con `./tests.sh`
  en verde.
- [x] 4.2 Hacer que `Amount` pueda cambiar su valor sin pintarse de nuevo (decisión 8).
  Tests en `tests/ui/test_base.py` (RF-17, RNF-10): después de cambiarlo muestra el nuevo
  importe con formato. Se verifica con `./tests.sh` en verde.
- [x] 4.3 Escribir las horas en `EstimateLineRow` con `HoursField`, recalcular el importe
  de la orden y el del entregable sin repintar, y guardar (decisión 8). Tests en
  `tests/ui/test_job_page.py`, leyendo la base de datos (RF-14, RF-15, RF-17, RF-41,
  RNF-7, ADR-0018): CA-3, CA-4 y CA-11, también al volver a abrir; CA-5 y CA-6, con un
  catálogo propio; CA-8, con las cuatro entradas, y que unas horas válidas quitan el error;
  CA-9, vaciando y con 0; salir sin cambiar no guarda; escribir en dos órdenes seguidas
  conserva las dos. Se verifica con `./tests.sh` en verde.
- [x] 4.4 Avisar si no se pueden guardar las horas y guardar lo pendiente al salir de
  cualquier campo de horas. Tests en `tests/ui/test_job_page.py` (RNF-7, RNF-10): CA-13,
  con la orden que sigue mostrando sus horas; «Unas horas guardan lo pendiente». Con dos
  pestañas: horas en órdenes distintas; en la misma, vale la última; salir sin cambiar unas
  horas antiguas no las devuelve; escribir en un entregable quitado en la otra lo quita de
  la página sin cambiar el otro. Se verifica con `./tests.sh` en verde.
- [x] 4.5 Añadir a `tests/browser` un campo de horas con su error a 1366 × 768, sin
  desplazamiento horizontal (RNF-9, C-UI-3). Se verifica con `./tests-browser.sh` en
  verde.
- [x] 4.6 Medir RNF-5 con un encargo de 10 entregables con 12 órdenes: desde que se sale
  del campo de horas hasta que se ve el importe del entregable, en Chrome, y anotarlo en
  `docs/prd/mediciones-rnf.md`. Se verifica con un resultado de 1 segundo o menos; si no
  cumple, se para.
- [x] 4.7 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-3 a CA-9, CA-11; CA-12, matando el contenedor con
  `docker kill`; CA-13, con un directorio de datos sin escritura y la página desplazada;
  escribir las horas solo con el teclado, pasando de una orden a otra con Tab; dos
  pestañas. Con `./components.sh`, los estados de `HoursField` y `DeliverableEstimate`.
  - Comprobado el 21/12/2026, con 690 tests en `./tests.sh`, 9 en `./tests-browser.sh` y todos
    los commits con el ámbito `E2-H1.T4`:
    - A mano, con `./start.sh` y Chrome a 1366 × 768, con un encargo nuevo y un entregable
      «Perspectiva peatonal interior»: CA-3, 0,7 en la 140-108 y 8 en la 140-110 dan 15,40 €,
      56,00 € y 71,40 €, guardados; CA-4, con 7 la 140-110 da 49,00 € y el entregable 64,40 €;
      CA-8, `0,333`, `-1`, `abc` y `0.5` dejan el error debajo del campo, con lo escrito, y la
      orden y el disco con 7 h; con `0,5` el error se va y la orden da 3,50 €; un 1 con 25 ceros
      dice «Esas horas son demasiadas…»; CA-9, vaciar el campo o escribir 0 deja la orden en 0,00 €
      y el entregable baja 56,00 €, con el campo vacío; CA-11, con un segundo entregable las horas
      del primero no mueven el segundo. CA-5 y CA-6 (tarifas de 22,50 €/h) y los saltos de
      precisión: solo con test de interfaz, porque piden un catálogo propio.
    - CA-12: se escribieron 3 h en la 140-109 del segundo entregable, se salió del campo y se
      mató el contenedor con `docker kill`; al volver a arrancar, la orden tenía 3 h y 66,00 €.
    - CA-13: con `chmod -R a-w` en el directorio de datos y la página desplazada 1267 px, el
      aviso quedó a la vista (borde superior a 0 px), la orden siguió con 5 h y 110,00 €, y no
      había nada en disco; al devolver el permiso y salir de otro campo de horas sin cambiarlo,
      el aviso se fue y las 5 h se guardaron.
    - Con el teclado solo: Tab desde la 140-100 pasa a la 140-101, a la 140-102 y a la 140-103
      con el foco en el campo siguiente y sin repintar nada; las tres órdenes se guardan.
    - Dos pestañas (dos Chrome): horas en órdenes distintas, se conservan las dos; en la misma
      orden vale la última; salir de un campo con horas antiguas, sin cambiarlas, no las
      devuelve; escribir en un entregable que la otra pestaña ha quitado lo quita de la página
      y deja el otro entregable intacto.
    - Con `./components.sh` se miraron los estados de `HoursField` (vacías, con horas, no
      válidas) y de `DeliverableEstimate` (con horas, sin horas, sin órdenes); sin
      desplazamiento horizontal en ninguno. Al mirarlos y la página del encargo se vieron dos
      defectos, corregidos en `fix(E2-H1.T4)`: los importes quedaban más arriba que el resto de la
      fila (`Amount` se estiraba en alto dentro de la rejilla; ahora ocupa solo el ancho) y el error
      se partía en cinco líneas (el campo pasa de 7 a 12 rem y el error ocupa tres). Un test de
      `tests/browser` comprueba que el importe de cada orden está en la línea de su código.
    - RNF-5: de 62 a 95 ms en 13 medidas, en Chrome, con 10 entregables de 12 órdenes (umbral de
      1 s); anotado en `docs/prd/mediciones-rnf.md`.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan su RF, RNF o ADR.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-21-adversarial-review-E2-H1.T4.md`. Sus cuatro hallazgos (AR-1 y AR-2, Major;
      AR-3 y AR-4, Minor) están cerrados con la aprobación del usuario.
    - P-4: cada tarea tiene su commit, y cada corrección posterior, el suyo.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: «Horas», «Importe» y «Tarifa» están en el glosario o son nombres corrientes de columna;
      en el código, `HoursField`, `Amount.set_value` y `HOURS_TOO_BIG` no son términos del dominio.
    - C-UI-1: textos en castellano, horas con coma, importes y tarifas con su formato. C-UI-2:
      `tests/ui/test_base.py`, `test_estimate.py` y `test_job_page.py`. C-UI-3: tres tests de
      `tests/browser` (sin desplazamiento con el error, importes en su línea y teclado). C-UI-4:
      ningún color literal. C-UI-5: los estados están en el catálogo y el test que los abre
      pasa. C-UI-6: Tab pasa de una orden a otra, el error lo lee el campo y el foco no se pierde
      al recalcular.
    - N-FUN-1: los scenarios de `estimates` de escribir horas, horas no válidas, importe que no
      se calcula y orden sin horas, y los de `jobs` sobre el aviso de las horas, tienen su test.
      N-FUN-2: CA-3 a CA-9, CA-11, CA-12 y CA-13, a mano arriba; CA-10 ya estaba en T3.
    - P-1: la integración continua tras el push.

## 5. E2-H1.T5 · Confirmar antes de quitar un entregable con horas

- [x] 5.1 Añadir la pieza base `ConfirmDialog` (decisión 9), con su estado en el docstring
  y en el catálogo de estados. Tests en `tests/ui/test_base.py` (RF-11): devuelve que se
  confirma al pulsar el botón de la acción y que no al pulsar «Cancelar» o al cerrarlo.
  Añadirla a la guía de interfaz (§4), con la aprobación del usuario. Se verifica con
  `./tests.sh` en verde.
- [x] 5.2 Pedir confirmación al quitar un entregable con horas en `DeliverableList`
  (decisión 9). Tests en `tests/ui/test_job_page.py`, leyendo la base de datos (RF-11,
  RNF-7): CA-14 con sus tres scenarios (cancelar, confirmar y sin horas, sin diálogo);
  con dos pestañas, si la otra quita el entregable mientras el diálogo está abierto, al
  confirmar no falla ni quita otro. Se verifica con `./tests.sh` en verde.
- [x] 5.3 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-14, también con el teclado (Escape cancela); con
  `./components.sh`, el estado de `ConfirmDialog`. Recorrer también lo que los tickets T1 y
  T2 dejan para el final de la historia (N-FUN-2): con un catálogo cambiado, la tarifa
  fijada en el encargo y la del catálogo en otro encargo (T1); la apertura de datos de la
  versión 4 se recorrió en 2.8 (T2).
  - Comprobado el 21/12/2026, con 709 tests en `./tests.sh`, 10 en `./tests-browser.sh` y todos
    los commits con el ámbito `E2-H1.T5`:
    - A mano, con `./start.sh` y Chrome a 1366 × 768, con un directorio de datos propio: CA-14, un
      entregable sin horas se quita sin preguntar; con 8 h en la 140-110, «Quitar» pregunta
      «¿Quitar «Perspectiva peatonal interior» y sus horas? Se pierde su estimación.»; «Cancelar» lo
      deja con sus 8 h, también al recargar; confirmar lo quita, también al recargar; sin
      desplazamiento horizontal con el diálogo abierto.
    - Con el teclado solo: Enter en «Quitar» abre el diálogo con el foco dentro; Tab recorre
      «Cancelar» y «Quitar»; Escape cancela y devuelve el foco al «Quitar» de la fila; Enter en el
      «Quitar» del diálogo confirma.
    - Dos pestañas (dos Chrome): las dos preguntan por el mismo entregable; la segunda confirma y
      después la primera, sin error y con el otro entregable intacto, también al recargar.
    - T1, con un catálogo cambiado (140-100 de 22,00 a 30,00 €/h): el encargo que ya tenía el
      entregable sigue en 22,00 €/h (2 h dan 44,00 €) y el encargo nuevo trae 30,00 €/h (60,00 €).
      La apertura de datos de la versión 4 se recorrió en 2.8 (T2).
    - Con `./components.sh`, el estado «abierto» de `ConfirmDialog`: pregunta, «Cancelar» y «Quitar»,
      sin desplazamiento horizontal; Escape lo cierra.
    - P-2: `tests/domain/test_test_citations.py` pasa; los tests nuevos citan RF-11 y RNF-7, ADR-0016
      o ADR-0017.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-21-adversarial-review-E2-H1.T5.md`. Sus tres hallazgos (AR-1, Major; AR-2 y
      AR-3, Minor) están cerrados con la aprobación del usuario. AR-1 la reprodujo el revisor y yo,
      en Chrome: escribir horas y pulsar «Quitar» sin salir del campo quitaba el entregable sin
      preguntar.
    - P-4: cada tarea tiene su commit, y cada corrección posterior, el suyo.
    - P-5: ni emails, ni IBAN ni firmas en el diff.
    - P-6: «Entregable» está en el glosario y «horas» es un nombre corriente de columna; en el
      código, `ConfirmDialog` y `has_written_hours` no son términos del dominio.
    - C-UI-1: textos en castellano. C-UI-2: `tests/ui/test_base.py`, `test_job_page.py` y
      `test_component_catalog.py`. C-UI-3: sin desplazamiento horizontal con el diálogo, a mano; el
      test de `tests/browser` de AR-1 recorre el caso real. C-UI-4: ningún color literal. C-UI-5: el
      estado «abierto» está en el catálogo y su test, que comprueba que el diálogo está abierto,
      pasa. C-UI-6: Escape cancela, el foco entra en el diálogo y vuelve al botón de la fila.
    - N-FUN-1: los tres scenarios de CA-14 de `jobs` tienen su test. N-FUN-2: CA-14 a mano,
      arriba, y lo que T1 y T2 dejaron para el final.
    - P-1: la integración continua tras el push.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E2-H1.T5), `/openspec-archive-change` y el pull request de la
  historia.
