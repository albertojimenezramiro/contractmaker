# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e1/e1-h5-choose-documents`, con un pull request al terminar el
último ticket. Las tareas de verificación del final de cada grupo no producen commit salvo
que cambien ficheros.

## 1. E1-H5.T1 · El encargo pide documentación

- [x] 1.1 Cambiar el nombre del tipo del catálogo a `RequiredDocumentType` y el campo de
  `Catalog` a `required_document_types` (design, decisión 1), sin cambiar el
  comportamiento. Poner al día el glosario, que añade los nombres del tipo, y el `README.md`
  (§3.1), que dice cómo se distinguen los dos. Se verifica con `./tests.sh` en verde, sin
  cambiar ninguna aserción salvo los nombres, y leyendo los dos documentos.
- [x] 1.2 Añadir `position` a `RequiredDocumentType`, que pone el cargador, desde 1. Test en
  `tests/integration/test_configuration.py` (RF-12, ADR-0009): las posiciones siguen el
  orden del fichero. Se verifica con `./tests.sh` en verde.
- [x] 1.3 Añadir `RequiredDocument` y, en `Job`, `required_documents`,
  `add_required_document` y `remove_required_document` (decisión 2). Tests en
  `tests/domain/test_job.py` (RF-12, RF-39, RF-40): copia la descripción y la posición; uno
  repetido es un `DuplicateRequiredDocumentError` y sigue una sola vez; el orden es el del
  catálogo, añadidos en otro; con la misma posición, va antes el primero que se añadió;
  con el catálogo reordenado, los ya añadidos no se mueven; al quitar uno quedan los demás
  en orden; quitar uno que no está es un `UnknownRequiredDocumentError`; uno quitado se
  puede volver a añadir, y toma el texto y la posición del tipo que se le da; con «PDF
  generado» no se añade ni se quita, y los recibidos en el constructor se conservan. Se
  verifica con `./tests.sh` en verde.
- [x] 1.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1 a
  C-DOM-3 y la condición propia del ticket (el glosario y el `README.md` distinguen el tipo
  del catálogo y el documento del encargo).
  - N-FUN-1: el ticket no cierra ningún criterio. Las reglas del dominio en las que se
    apoyan CA-1 a CA-5 y CA-7 a CA-9 tienen sus tests en `tests/domain/test_job.py`.
  - N-FUN-2: sin capa de interfaz, se recorre al terminar la historia (tarea 4.4).
  - C-DOM-1 y P-2: `test_layers` y `test_test_citations` en verde. C-DOM-2 y C-DOM-3: el
    ticket no añade cantidades, redondeos ni fechas; la posición es un entero.
  - P-5: el diff no tiene emails ni IBAN. P-6: `RequiredDocument`, `required_documents`,
    `RequiredDocumentType` y `required_document_types` están en el glosario.
  - Condición propia: el glosario (entrada «Documentación requerida») y el `README.md`
    (§3.1) dicen cómo se llaman los dos.
  - P-1 se comprueba con la integración continua tras el push del ticket. En local
    (20/12/2026), las comprobaciones de `tests.sh`, con los niveles de tests en paralelo:
    lint, formato, 471 tests, prueba de humo e imagen de producción en verde.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 2. E1-H5.T2 · Guardar la documentación elegida

- [x] 2.1 Añadir la migración 4, con la tabla `required_documents` (decisión 3). Tests en
  `tests/integration/test_migrations.py` (RF-4, ADR-0016): un directorio nuevo queda en la
  versión 4; una base de datos en la versión 3, con el 20260025 y un entregable anotado, se
  copia, pasa a la 4 y conserva sus datos. Se verifica con `./tests.sh` en verde.
- [x] 2.2 Guardar y leer la documentación en los dos repositorios, con `add` y `save` en la
  misma transacción (decisión 3). Tests en `tests/integration/test_job_repository.py` (RF-4,
  RF-12, RF-39, RNF-7, ADR-0018): comunes a los dos, con `get` y con `list_jobs`, el orden y
  los textos, también con dos documentos en la misma posición; un documento añadido después
  de leer el encargo queda en su sitio; quitar uno y guardar; cada encargo, los suyos; un
  cambio sin guardar no queda; un encargo con «PDF generado» se lee entero. Solo en SQLite:
  un fallo al insertar un documento da `JobNotSavedError` si es de escritura, deja lo
  anterior entero, entregables incluidos, y permite guardar después. Se verifica con
  `./tests.sh` en verde.
- [x] 2.3 Poner al día el modelo de datos del `README.md` (§3.1 y §3.2): `RequiredDocument`
  está implementado (versión 4), `catalog_position` deja de ser una propuesta, el `id` cambia
  en cada guardado y cada descripción va una vez por encargo. Se verifica comparándolo con
  el esquema de una base de datos nueva (`PRAGMA table_info`) y pintando el diagrama.
- [x] 2.4 Añadir a `tests/integration/test_durability.py` el cierre forzado después de añadir
  un documento con `OpenJobs` (RNF-7, RF-4, ADR-0016; CA-8). Se comprueba que el test falla
  si el proceso no llama a `save`. Se verifica con `./tests.sh` en verde.
- [x] 2.5 Medir la lista con 500 encargos de 10 entregables y 6 documentos, en Chrome y como
  las mediciones anteriores, y añadir la fila a RNF-6 en `docs/prd/mediciones-rnf.md`. Se
  verifica con un resultado de 2 segundos o menos; si no cumple, se para y se aplica lo que
  dice ADR-0016.
- [x] 2.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DAT-1 y
  C-DAT-2. A mano, con `./start.sh`, abrir una copia de un directorio de datos en la
  versión 3 y comprobar la copia previa, los encargos y sus entregables.
  - N-FUN-1: el ticket no cierra ningún criterio. Los scenarios de `job-storage` que le
    tocan tienen su test en `tests/integration`, salvo los tres de las dos pestañas, que van
    en E1-H5.T4.
  - N-FUN-2: sin capa de interfaz, se recorre al terminar la historia (tarea 4.4).
  - C-DAT-1: la migración 4 es nueva y las tres anteriores no cambian; su test migra desde
    la versión 3 y comprueba la copia previa.
  - C-DAT-2: `add`, `save`, `get` y `list_jobs` pasan los mismos tests en los dos
    repositorios; los fallos a mitad del guardado son solo de SQLite.
  - A mano (20/12/2026), con `./start.sh` y Chrome sin interfaz, sobre una copia de un
    directorio de datos creado con el código de `main` (versión 3) y tres encargos: uno con
    dos entregables y una nota, uno con «PDF generado» y uno vacío. Queda la copia
    `contractmaker-v3-….sqlite3` en la versión 3 y sin la tabla nueva; la base de datos pasa
    a la 4; la lista muestra los tres encargos con sus datos, y las páginas del 20260025 y
    el 20260026, su cliente, proyecto, fecha, entregables y nota. Un segundo arranque no
    hace otra copia.
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 3. E1-H5.T3 · Los 6 tipos de documentación en el catálogo

- [x] 3.1 Añadir a `config-sample/catalogos.toml` los 4 tipos que faltan, en el orden de la
  plantilla. Test en `tests/integration/test_configuration.py` (RF-32, RF-33, ADR-0009), en
  lugar del de los dos tipos: las 6 descripciones, enteras, escritas en el test y en orden.
  Se verifica con `./tests.sh` en verde y comparando los 6 textos con los de `docs/flujo
  actual/plantillas/tipos de documentación especificaciones.odt` con un script de un solo
  uso: tienen que ser idénticos.
- [x] 3.2 Rechazar un catálogo con una descripción de documentación repetida (decisión 4).
  Tests en `tests/integration/test_configuration.py` (RF-12, RF-33, ADR-0009): el tercero
  igual que el primero da un error con el fichero y los dos números; dos vacías dan solo su
  error de vacío. Se verifica con `./tests.sh` en verde.
- [x] 3.3 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-CFG-1 y
  C-CFG-2.
  - N-FUN-1: el ticket no cierra ningún criterio. Los scenarios de `configuration` tienen
    sus tests en `tests/integration/test_configuration.py`.
  - N-FUN-2: sin capa de interfaz, se recorre al terminar la historia (tarea 4.4).
  - C-CFG-1: no hay claves nuevas, pero sí una regla: una descripción de documentación
    repetida. El mensaje dice el fichero, el número del tipo que la repite y el del primero
    que la tiene, y lo comprueban sus tests; dos vacías dan solo su error de vacío.
  - C-CFG-2: los 6 tipos están en `config-sample/catalogos.toml`, sin datos personales.
    Comparados con `tipos de documentación especificaciones.odt` (20/12/2026) con un script
    de un solo uso, los 6 textos son idénticos.
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 4. E1-H5.T4 · Elegir la documentación en la página

- [x] 4.1 Añadir `RequiredDocumentList` (decisión 5), con sus estados en el docstring y en el
  catálogo de estados. Tests en `tests/ui/test_required_document_list.py` (RF-12, RF-39,
  RNF-2, RNF-7): una casilla por tipo, en orden y con la descripción entera; marcadas las
  que pide el encargo; sin ninguna, lo dice, y deja de decirlo al marcar; un documento que ya
  no está en el catálogo sale marcado en su posición y, al desmarcarlo, desaparece; con una
  descripción corregida en el catálogo se ven las dos; cada pulsación guarda una sola vez.
  Añadir a la guía de interfaz el componente (§4) y el patrón de elegir con casillas (§5):
  para un conjunto corto del catálogo en el que cada elemento va una sola vez. Se verifica
  con `./tests.sh` en verde.
- [x] 4.2 Ponerla en `JobPage`, después de los entregables (decisiones 5 y 6). Tests en
  `tests/ui/test_job_page.py`, leyendo la base de datos (RF-12, RF-32, RNF-7, RNF-10,
  ADR-0018): CA-1 a CA-5, también al volver a abrir; CA-6 y CA-7, con los 6 tipos del
  catálogo de ejemplo; CA-9, con la casilla marcada; marcar un documento guarda un cambio del
  cliente pendiente y quita el aviso. Con dos pestañas: marcar uno distinto en cada una deja
  los dos; marcar el que ya se marcó en la otra lo deja una vez; desmarcar el que ya se
  desmarcó no cambia los demás; si la otra pestaña no pudo guardar, el aviso sale también en
  esta. Se verifica con `./tests.sh` en verde.
- [x] 4.3 Apuntar en el README de E3 que, con «PDF generado», la documentación no se puede
  añadir ni quitar desde la página. Se verifica leyendo la nota.
- [x] 4.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6 y las condiciones
  propias del ticket (el patrón en la guía de interfaz y la nota en el README de E3). A mano,
  con `./start.sh` y Chrome a 1366 × 768: CA-1 a CA-6; CA-7, con las 6 descripciones sin
  recortar ni desplazamiento horizontal; marcar y desmarcar solo con el teclado, sin perder
  el foco; doble clic en una casilla; CA-8, matando el contenedor con `docker kill`; CA-9,
  con un directorio de datos de prueba sin escritura y la página desplazada hasta abajo,
  donde el aviso tiene que verse; dos pestañas. Con `./components.sh`, los estados de
  `RequiredDocumentList` y `JobPage`. Recorrer también lo que los tickets T1, T2 y T3 dejan
  para el final de la historia (N-FUN-2).
  - N-FUN-1: CA-1 a CA-7 y CA-9 tienen su scenario en las specs y su test en
    `tests/ui/test_job_page.py`; CA-8, en `tests/integration/test_durability.py`.
  - N-FUN-2 (20/12/2026), con `./start.sh` y Chrome sin interfaz a 1366 × 768, con ratón y
    teclado enviados al navegador y leyendo la base de datos: CA-1 a CA-6, también al volver
    a abrir; CA-7, las 6 descripciones sin recortar ni desplazamiento horizontal; con el
    teclado, Tab hasta la primera casilla y Espacio para marcar y desmarcar, sin perder el
    foco; con doble clic, la casilla queda como lo guardado; CA-8, con `docker kill`; CA-9,
    con los datos sin escritura y la página abajo del todo, el aviso se ve arriba, la casilla
    sigue marcada y el siguiente guardado se lleva el cambio pendiente; dos pestañas. De los
    tickets anteriores: con un catálogo cambiado, lo que pide el encargo se queda en su sitio
    y lo que ya no está se puede desmarcar (T1); con una descripción repetida, la herramienta
    no arranca y dice cuál (T3). La apertura de datos de la versión 3 se recorrió en 2.6 (T2).
  - C-UI-1 y C-UI-4: los textos, en castellano; `test_theme` en verde. C-UI-2:
    `tests/ui/test_required_document_list.py`. C-UI-5: `RequiredDocumentList` lista sus tres
    estados, que están en el catálogo, y el patrón está en la guía (§5).
  - C-UI-3 y C-UI-6: los tres estados de `RequiredDocumentList` y los tres de `JobPage` en
    `./components.sh`, sin desplazamiento horizontal ni etiquetas recortadas, y la lista de
    la guía (§7) sobre ellos.
  - Condiciones propias: el patrón de elegir con casillas está en la guía de interfaz y la
    nota, en el README de E3.
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket. En local, las
    comprobaciones de `tests.sh`, en paralelo: lint, formato, 519 tests, cobertura del 100 %,
    prueba de humo e imagen de producción en verde.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E1-H5.T4), `/openspec-archive-change` y el pull request de la
  historia, con el que se completa E1.
