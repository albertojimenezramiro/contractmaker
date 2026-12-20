# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e1/e1-h4-choose-deliverables`, con un pull request al terminar el
último ticket. Las tareas de verificación del final de cada grupo no producen commit salvo
que cambien ficheros.

## 1. E1-H4.T1 · El encargo tiene entregables, con su nota

- [x] 1.1 Añadir `Deliverable` y, en `Job`, `deliverables`, `add_deliverable` y
  `remove_deliverable` (design, decisión 1). Tests en `tests/domain/test_job.py` (RF-9,
  RF-11, RF-39, RF-40): un entregable copia los dos textos de su tipo y nace sin nota; dos
  del mismo tipo son distintos; el orden es el de añadir; al quitar uno de dos iguales se
  va ese; quitar uno que no está es un `UnknownDeliverableError`; con «PDF generado» no se
  añade ni se quita. Se verifica con `./tests.sh` en verde.
- [x] 1.2 Añadir `set_deliverable_note` y `NOTE_MAX_LENGTH` (decisión 1). Tests en
  `tests/domain/test_job.py` (RF-10, RF-40): cada uno de dos iguales conserva su nota; se
  quitan los espacios de los extremos y una de solo espacios queda vacía; 140 caracteres
  se aceptan enteros y 141 se rechazan, sin cambiar la nota anterior; anotar uno quitado es
  un error; con «PDF generado» no se anota. Se verifica con `./tests.sh` en verde.
- [x] 1.3 Apuntar en el README de E2 que los entregables creados en E1 no tienen órdenes
  habituales (RF-41), para decidir allí qué se hace con ellos. Se verifica leyendo la nota.
- [x] 1.4 Fijar que el total de un encargo con entregables sin órdenes de trabajo es 0,00 €
  (AR-2). Test en `tests/domain/test_calculation.py` (RF-5, ADR-0014), con un entregable, y
  corregir el docstring de `tests/ui/test_job_list.py` que lo contradice. El código ya lo
  cumple. Se verifica con `./tests.sh` en verde.
- [x] 1.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1 a
  C-DOM-3 y la condición propia del ticket (la nota en el README de E2).
  - N-FUN-1: el ticket no cierra ningún criterio. Las reglas del dominio en las que se
    apoyan CA-2, CA-3, CA-4, CA-5, CA-6 y CA-8 tienen sus tests en
    `tests/domain/test_job.py`.
  - N-FUN-2: sin capa de interfaz, se recorre al terminar la historia (tarea 5.6).
  - C-DOM-1 y P-2: `test_layers` y `test_test_citations` en verde. C-DOM-2 y C-DOM-3: el
    ticket no añade cantidades, redondeos ni fechas.
  - P-5: el diff no tiene emails ni IBAN. P-6: `Deliverable`, `deliverables`, `note` y
    `DeliverableType` son los del glosario; no hay términos del dominio nuevos.
  - Condición propia: la nota está en el README de E2, en «Pendiente de E1-H4».
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 2. E1-H4.T2 · Guardar los entregables

- [x] 2.1 Llevar `transaction()` a `persistence/transaction.py` y hacer que se recupere de
  un fallo al confirmar y de una transacción que SQLite ya ha deshecho (decisión 3). Tests
  en `tests/integration/test_transaction.py` (RNF-7, ADR-0016): en los dos casos sale el
  error original, no queda nada a medias y la transacción siguiente funciona. Se verifica
  con `./tests.sh` en verde.
- [x] 2.2 Añadir la migración 3, con la tabla `deliverables` (decisión 2). Tests en
  `tests/integration/test_migrations.py` (RF-4, ADR-0016): un directorio nuevo queda en la
  versión 3; una base de datos en la versión 2 con el 20260025 se copia, pasa a la 3 y
  conserva sus datos. Se verifica con `./tests.sh` en verde.
- [x] 2.3 Guardar y leer los entregables en los dos repositorios, con `add` y `save` en una
  transacción (decisiones 2 y 3), y hacer que `Job` y `Deliverable` reciban en su
  constructor los entregables y la nota ya guardados (decisión 1). Tests en `tests/integration/test_job_repository.py`
  (RF-4, RF-9, RF-10, RF-11, RF-39, RNF-7, ADR-0018): comunes a los dos, el orden, los
  textos y las notas, con `get` y con `list_jobs`; quitar uno y guardar; cada encargo, los
  suyos; un cambio de nota sin guardar no queda; un encargo con «PDF generado» y
  entregables anotados se lee entero y sigue bloqueado (AR-1). Solo en SQLite: un fallo al insertar un
  entregable da `JobNotSavedError` si es de escritura, deja el cliente y los entregables
  anteriores y permite guardar después. Se verifica con `./tests.sh` en verde.
- [x] 2.4 Poner al día el modelo de datos del `README.md` (§3) con lo que ha quedado en la
  base de datos: en §3.1, que están implementados `Job`, con la fecha de comienzo (versión
  2), y `Deliverable` (versión 3), en lugar de solo `Job` en la versión 1; en §3.1 y §3.2,
  que el `id` de `Deliverable` da también el orden en que se añadieron (RF-9) y cambia en
  cada guardado, así que nada fuera de la persistencia lo usa. Se verifica comparando el
  diagrama y la tabla de atributos con el esquema de una base de datos nueva
  (`PRAGMA table_info`) y pintando el diagrama.
- [x] 2.5 Añadir a `tests/integration/test_durability.py` el cierre forzado después de
  añadir y anotar un entregable con `OpenJobs` (RNF-7, RF-4, ADR-0016; CA-9). Se comprueba
  que el test falla si el proceso no llama a `save`. Se verifica con `./tests.sh` en verde.
- [x] 2.6 Medir la lista con 500 encargos de 10 entregables, en Chrome y como las
  mediciones anteriores, y añadir la fila a RNF-6 en `docs/prd/mediciones-rnf.md`. Se
  verifica con un resultado de 2 segundos o menos; si no cumple, se para y se aplica lo que
  dice ADR-0016.
- [x] 2.7 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DAT-1 y
  C-DAT-2. A mano, con `./start.sh`, abrir una copia de un directorio de datos en la
  versión 2 y comprobar la copia previa y los encargos.
  - N-FUN-1: el ticket no cierra ningún criterio. Los scenarios de `job-storage` que le
    tocan tienen su test en `tests/integration`, salvo los dos de las pestañas, que van en
    E1-H4.T4 («Dos pestañas añaden entregables») y E1-H4.T5 («Una pestaña anota un
    entregable que se ha quitado en otra»).
  - N-FUN-2: sin capa de interfaz, se recorre al terminar la historia (tarea 5.6).
  - C-DAT-1: la migración 3 es nueva y las dos anteriores no cambian; su test migra desde
    la versión 2 y comprueba la copia previa.
  - C-DAT-2: `add`, `save`, `get` y `list_jobs` pasan los mismos tests en los dos
    repositorios; los fallos a mitad del guardado son solo de SQLite.
  - A mano (20/12/2026), con `./start.sh` y Chrome, sobre una copia de un directorio de
    datos creado con el código de `main` (versión 2) y tres encargos: uno completo, uno con
    «PDF generado» y uno vacío. Queda la copia `contractmaker-v2-….sqlite3` en la versión 2
    y sin la tabla nueva; la base de datos pasa a la 3; la lista muestra los tres encargos
    con sus datos, y la página del 20260025, su cliente, su proyecto y su fecha.
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 3. E1-H4.T3 · Los 8 tipos de entregable en el catálogo

- [x] 3.1 Añadir a `config-sample/catalogos.toml` los 7 tipos que faltan, en el orden de la
  plantilla, con sus órdenes habituales de la 140-100 a la 140-111. Tests en
  `tests/integration/test_configuration.py` (RF-32, RF-33, ADR-0009): los 8 nombres cortos
  en orden; cada descripción, entera y escrita en el test, con «*.JPG» en la nocturna
  interior; cada nombre corto es el principio de su descripción, hasta «a una resolución»;
  las órdenes habituales de cada uno. Se verifica con `./tests.sh` en verde y comparando
  los 8 textos con los de `docs/flujo actual/plantillas/tipos de entregables.odt` con un
  script de un solo uso: la única diferencia es la errata.
- [x] 3.2 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-CFG-1 y
  C-CFG-2.
  - N-FUN-1: el ticket no cierra ningún criterio. Los dos scenarios de `configuration` que
    cambian tienen sus tests en `tests/integration/test_configuration.py`.
  - N-FUN-2: sin capa de interfaz, se recorre al terminar la historia (tarea 5.6).
  - C-CFG-1: el ticket no añade claves ni reglas, solo siete entradas con las claves que ya
    se validan. Los tests de esos mensajes siguen pasando; tres editan ahora la
    «Perspectiva peatonal exterior», que es el primer tipo del fichero, y el de la orden
    habitual que no existe, el último (AR-1 de la revisión adversarial).
  - C-CFG-2: los 8 tipos están en `config-sample/catalogos.toml`. Comparados con
    `tipos de entregables.odt` (20/12/2026) con un script de un solo uso, 7 descripciones
    son idénticas y la de la nocturna interior solo cambia «*JPG» por «*.JPG».
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 4. E1-H4.T4 · Añadir y ver los entregables en la página

- [x] 4.1 Sacar de `JobDataForm` a `JobSaver` el aviso, el guardado y el reintento, y
  crearlo en `JobPage`, a la vista al desplazarse (decisión 4). El estado «no guardado»
  pasa a `JobSaver`, en el docstring, en el catálogo de estados y en la guía (§4), que en
  «Editar» dice que el aviso es uno por página y se queda a la vista. Los tests de
  `tests/ui/test_job_page.py` sobre el aviso y el reintento siguen pasando sin cambiar sus
  aserciones; uno nuevo (RNF-7) comprueba que hay un solo aviso, hijo directo de la página.
  Se verifica con `./tests.sh` en verde.
- [x] 4.2 Añadir `DeliverablePicker` (decisión 5), con sus estados en el docstring y en el
  catálogo. Tests en `tests/ui/test_deliverable_picker.py` (RF-9, RF-32, RNF-2): los tipos
  en el orden del catálogo; sin elegir, el botón está deshabilitado; al elegir cada uno se
  ve su descripción completa y no se avisa; al pulsar se avisa con el tipo, que sigue
  elegido. Añadirlo a la guía (§4) con el patrón de añadir desde el catálogo (§5). Se
  verifica con `./tests.sh` en verde.
- [x] 4.3 Añadir `DeliverableList`, que muestra el nombre corto de cada entregable, y
  ponerla en `JobPage` con `DeliverablePicker`, con el `Catalog` que pasa `setup()`
  (decisiones 5 y 6). Estados en el docstring, en el catálogo y en la guía (§4). Tests en
  `tests/ui/test_job_page.py`, leyendo la base de datos (RF-9, RF-32, RNF-7, RNF-10,
  ADR-0018): CA-1, CA-2 y CA-8, también al volver a abrir; CA-7, con los 8 tipos del
  catálogo de ejemplo; sin entregables, lo dice; elegir sin pulsar no guarda; CA-10, con el
  entregable a la vista; salir del cliente sin cambiarlo guarda el entregable pendiente y
  quita el aviso; dos pestañas añaden uno cada una y quedan los dos. Añadir la ruta del
  encargo a la superficie HTTP del `README.md` (§4.1). Se verifica con `./tests.sh` en
  verde.
- [x] 4.4 Apuntar en el README de E3 que, con «PDF generado», los entregables no se pueden
  añadir, quitar ni anotar desde la página. Se verifica leyendo la nota.
- [x] 4.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-APP-1, C-APP-2, C-UI-1 a C-UI-6 y
  la condición propia del ticket (la nota en el README de E3). A mano, con `./start.sh` y
  Chrome a 1366 × 768: CA-1, CA-2, CA-7, con los 8 tipos, y CA-8; elegir y añadir solo con
  el teclado; CA-10, con un directorio de datos de prueba sin escritura, 10 entregables y
  la página desplazada hasta abajo, donde el aviso tiene que verse, y su reintento. Con
  `./components.sh`, los estados de `JobSaver`, `DeliverablePicker`, `DeliverableList`,
  `JobDataForm` y `JobPage`.
  - N-FUN-1: CA-1, CA-2, CA-7, CA-8 y CA-10 tienen su scenario en `jobs` y su test en
    `tests/ui/test_job_page.py`; «Dos pestañas añaden entregables» (`job-storage`),
    también.
  - N-FUN-2 (20/12/2026), con `./start.sh` y Chrome sin interfaz gráfica a 1366 × 768,
    manejado con un script que pulsa y teclea: CA-1, CA-2 y CA-8, también al volver a abrir;
    CA-7, los 8 tipos en el orden del catálogo, cada uno con su descripción entera; elegir
    y añadir solo con el teclado (Tab, flechas, Intro, Tab, Espacio); dos pestañas.
  - CA-10, con el directorio de datos en `0500`, 10 entregables y la página desplazada hasta
    abajo: el aviso se ve y el entregable también. A 768 de alto la página solo se desplaza
    34 px, así que se repitió con la ventana a 420: el aviso se queda en el borde superior y
    ningún campo lo tapa. Con el permiso devuelto, salir del cliente sin cambiarlo quita el
    aviso, y el entregable está en la base de datos.
  - C-APP-1: `test_layers` en verde. C-APP-2: `OpenJobs` no tiene operaciones nuevas; aun
    así, hay un test con dos pestañas.
  - C-UI-1 a C-UI-5: textos en castellano; tests de los componentes nuevos con `user`; sin
    desplazamiento horizontal con 10 entregables ni en los estados del catálogo; sin
    colores literales; estados en el docstring, en el catálogo y en la guía. No hay piezas
    base nuevas.
  - C-UI-6: pasada sobre los 11 estados de los cinco componentes.
  - Condición propia: la nota está en el README de E3, en «Pendiente de E1-H4».
  - En la tarea 4.1, un test que ya existía busca ahora el registro del fallo en
    `contractmaker.ui.job_saver`, porque el guardado ha cambiado de módulo; sus
    aserciones son las mismas.
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 5. E1-H4.T5 · Escribir la nota y quitar un entregable

- [x] 5.1 Llevar el campo que se guarda al salir de él de `JobDataForm` a `job_saver.py`
  (decisión 6), sin cambiar su comportamiento. Los tests de `tests/ui/test_job_page.py`
  siguen pasando sin cambios. Se verifica con `./tests.sh` en verde.
- [x] 5.2 Añadir la nota a cada fila de `DeliverableList` (decisión 6). Tests en
  `tests/ui/test_job_page.py`, leyendo la base de datos (RF-10, RNF-7): CA-3 y CA-4, con el
  campo vacío al salir; CA-5, con 140 caracteres guardados enteros y el límite del campo en
  140; salir sin cambiarla no guarda; si no se puede guardar, sale el aviso y la nota sigue
  en el campo. Se verifica con `./tests.sh` en verde.
- [x] 5.3 Añadir «Quitar» a cada fila, sin repintar las demás (decisión 6). Tests en
  `tests/ui/test_job_page.py`, leyendo la base de datos (RF-11, RF-10, RNF-7): CA-6, con
  dos iguales; al quitar el último, lo dice; quitar uno con la nota de otro escrita y sin
  salir de su campo conserva esa nota, llegue antes el clic o el `blur`; si no se puede
  guardar, sale el aviso. Con dos pestañas: anotar o quitar en una el que ya se quitó en la
  otra no cambia el que queda y hace desaparecer la fila. Se verifica con `./tests.sh` en
  verde.
- [x] 5.4 En la guía de interfaz (§4), pasar la «Primera vez» de `ConfirmDialog` de E1-H4 a
  E2. Se verifica leyendo la tabla.
- [ ] 5.5 Guardar el encargo también al anotar o quitar un entregable que ya se había quitado
  en otra pestaña (decisión 6; AR-3). Test en `tests/ui/test_job_page.py` (RF-10, RF-11,
  RNF-7): si la otra pestaña no pudo guardar y sigue sin poderse, el aviso sale también en
  esta; si ya se puede, queda guardado. Se verifica con `./tests.sh` en verde.
- [x] 5.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6 y la condición propia
  del ticket (`ConfirmDialog` en E2). A mano, con `./start.sh` y Chrome a 1366 × 768: CA-3,
  CA-4 y CA-6; CA-5, tecleando y pegando más de 140 caracteres; CA-9, matando el contenedor
  con `docker kill`; quitar uno nada más escribir la nota de otro, varias veces, con clic
  instantáneo y de 80 ms; dos pestañas. Con `./components.sh`, los estados de
  `DeliverableList`, `JobDataForm` y `JobPage`. Recorrer también los criterios que los
  tickets T1, T2 y T3 dejan para el final de la historia (N-FUN-2).
  - N-FUN-1: CA-3, CA-4, CA-5 y CA-6 tienen su scenario en `jobs` y su test en
    `tests/ui/test_job_page.py`; CA-9, en `job-storage`, con su test en
    `tests/integration/test_durability.py`. «Una pestaña anota un entregable que se ha
    quitado en otra» (`job-storage`) también tiene su test de interfaz.
  - N-FUN-2 (20/12/2026), con `./start.sh` y Chrome sin interfaz gráfica a 1366 × 768,
    manejado con scripts que pulsan y teclean, y leyendo la base de datos: CA-3, CA-4 y CA-6,
    también al volver a abrir; CA-5, tecleando 142 caracteres y pegando 200 con Ctrl+V, se
    queda en 140; CA-9, con `docker kill` 150 ms después de salir de la nota, el entregable y
    su nota siguen al volver a arrancar.
  - Quitar uno nada más escribir la nota de otro: 8 de 8 veces con clic instantáneo y 8 de 8
    con clic de 80 ms. Quitar el mismo que se está anotando no da errores. Dos pestañas,
    anotando y quitando en la segunda el que ya se quitó en la primera: su fila desaparece
    y el otro conserva su nota.
  - Del final de la historia, también CA-1, CA-2, CA-7, con los 8 tipos, y CA-8. CA-10, con
    el directorio de datos en `0500`: sale el aviso al quitar, al anotar y al añadir, el
    disco no cambia y, con el permiso devuelto, salir de una nota lo guarda todo.
  - C-UI-1 a C-UI-5: textos en castellano; tests con `user`; sin desplazamiento horizontal;
    sin colores literales; los estados de los componentes no cambian y el catálogo muestra
    ahora notas, una de 140 caracteres. No hay piezas base nuevas.
  - C-UI-6: pasada sobre los 8 estados de `DeliverableList`, `JobDataForm` y `JobPage`.
  - Condición propia: `ConfirmDialog` está en E2 en la guía de interfaz.
  - P-2: `test_test_citations` en verde. P-5: el diff no tiene emails ni IBAN. P-6: no hay
    términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push
  de la rama.
- En el último ticket (E1-H4.T5), `/openspec-archive-change` y el pull request de la
  historia.
