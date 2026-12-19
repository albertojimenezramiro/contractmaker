# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, en el orden de implementación de la historia; la
historia va en una rama, `e1/e1-h3-edit-job`, con un pull request al terminar el último
ticket. Las tareas de verificación del final de cada grupo no producen commit salvo que
cambien ficheros.

## 1. E1-H3.T1 · La página del encargo, que se abre desde la lista

- [x] 1.1 Añadir `PageHeader` a `contractmaker/ui/base.py` (design, decisión 3), con sus
  estados en el docstring y en el catálogo (con y sin enlace de vuelta), y usarla en
  `HomePage` sin enlace. Tests en `tests/ui/test_base.py` (RF-7, RNF-2): muestra su
  título; con `back`, «← Encargos» tiene `href` a `/` y un clic navega desde el servidor;
  sin él, no hay enlace. Se verifica con `./tests.sh` en verde.
- [x] 1.2 Añadir `JobPage` y `JobDataForm`, con los tres campos en solo lectura, la ruta
  `/encargo/{number}` en `contractmaker/app.py` y `job_path` (decisión 1), con sus estados
  en el catálogo. Tests en `tests/ui/test_job_page.py` (RF-7, RNF-10): los datos de CA-1 al
  abrir `/encargo/20260031`; una fecha guardada se ve «05/02/2027»; CA-8, con el número en
  el título y en ningún campo; 20269999 y `abc` dicen que no existe, con el enlace de
  vuelta. Añadir los dos componentes a la tabla de la guía de interfaz (§4). Se verifica
  con `./tests.sh` en verde.
- [x] 1.3 Abrir un encargo desde `JobList`, pulsando su fila o con el enlace de su número
  (decisión 2). Tests en `tests/ui/test_job_list.py` (RF-7): CA-1 completo, de la fila a la
  página; la plantilla del número enlaza a la ruta de `job_path` y detiene el clic. Se
  verifica con `./tests.sh` en verde.
- [x] 1.4 Abrir la página del encargo al crearlo, sin notificación (decisión 4), y quitar
  el vaciado del formulario y `JobList.refresh()`. Tests en `tests/ui/test_job_list.py`
  (RF-1, RF-2, RF-5, RF-6): al crear, se ve «Encargo 20260025» con el año en curso; al
  volver, el encargo está en la lista, no está el aviso de lista vacía y el formulario está
  vacío. Adaptar los tests que miraban la lista sin volver a abrirla. En la guía de
  interfaz: «Crear un encargo» sin la etapa de la notificación, «Encargo 20260025 creado»
  fuera de la tabla de avisos, y en «Editar» la regla de que se vuelve a la lista desde el
  servidor. Se verifica con `./tests.sh` en verde.
- [x] 1.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-APP-1, C-UI-1 a C-UI-6 y la
  condición propia del ticket (al crear se abre la página). A mano, con `./start.sh` y
  Chrome a 1366 × 768: CA-1 y CA-8; abrir con la fila, con el teclado y en otra pestaña con
  Ctrl, sin que cambie la actual; crear y volver. Con `./components.sh`, los estados de
  `PageHeader`, `JobPage`, `JobDataForm`, `HomePage` y `JobList`. El usuario aprueba
  `PageHeader` (C-UI-5).
  - N-FUN-1: CA-1 y CA-8 tienen su scenario en `jobs` y sus tests en
    `tests/ui/test_job_list.py` y `tests/ui/test_job_page.py`.
  - N-FUN-2 (19/12/2026), con `./start.sh`, un directorio de datos de prueba y Google
    Chrome 156 sin interfaz a 1366 × 768, con ratón y teclado del navegador: CA-1 desde la
    fila y CA-8; la fila, Tab e Intro sobre el número, y Ctrl sobre el número y sobre
    «← Encargos», que abren otra pestaña sin cambiar la actual; el botón Atrás; 20269999 y
    `abc`; crear un encargo, ver su página sin notificación y volver a la lista con el
    formulario vacío.
  - C-UI-3 y C-UI-6 (19/12/2026), con `./components.sh` a 1366 × 768 sobre los estados de
    `PageHeader`, `JobPage`, `JobDataForm`, `HomePage` y `JobList`: sin desplazamiento
    horizontal, sin botones de solo icono nuevos, cada estado con su texto y los textos
    según la guía.
  - C-APP-1, C-UI-4, P-2: `test_layers`, `test_theme` y `test_test_citations` en verde.
  - P-5: el diff no tiene emails ni IBAN.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.
  - C-UI-5 (19/12/2026): el usuario aprueba `PageHeader`.

## 2. E1-H3.T2 · El cliente y el proyecto se cambian en la página y se guardan al salir del campo

- [x] 2.1 Hacer editables el cliente y el proyecto en `JobDataForm`, guardándolos al salir
  del campo solo si han cambiado (decisión 5). Tests en `tests/ui/test_job_page.py` (RF-7,
  RF-1, RNF-7), leyendo la base de datos: CA-2, de la página a la lista; el proyecto
  vacío; CA-4, con el campo vacío al salir; salir sin cambiar no llama a `save`; CA-11, con
  dos usuarios que cambian cada uno un dato, y con el segundo saliendo antes de un cliente
  antiguo sin cambiarlo. Añadir a la guía de interfaz («Editar») la regla de guardar solo
  lo cambiado. Se verifica con `./tests.sh` en verde.
- [x] 2.2 Avisar si el cambio no se guarda, y reintentarlo (decisión 6), con el estado «no
  guardado» de `JobDataForm` en el catálogo. Tests en `tests/ui/test_job_page.py` (RNF-7,
  RNF-10, ADR-0018): CA-10, con el aviso, el campo con «Estudio Martín» y el error en el
  registro; el reintento al salir de otro campo sin cambiarlo quita el aviso y guarda; un
  segundo fallo lo deja; un error de programación no muestra el aviso. Añadir a la guía
  («Editar») la regla del reintento. Se verifica con `./tests.sh` en verde.
- [x] 2.3 Añadir a `tests/integration/test_durability.py` el cierre forzado después de un
  cambio (RNF-7, RF-4, ADR-0016): CA-9, un proceso cambia con `OpenJobs` el proyecto del
  20260031, ya guardado, y muere con `SIGKILL`; al reabrir, el cambio está. El código ya
  lo cumple: se comprueba que el test falla si el proceso no llama a `save`. Se verifica
  con `./tests.sh` en verde.
- [x] 2.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-APP-1, C-APP-2, C-UI-1 a C-UI-6. A
  mano, con `./start.sh` y Chrome a 1366 × 768: CA-2, pulsando «← Encargos» nada más
  escribir, varias veces, y con el botón Atrás; CA-4; CA-9, matando el contenedor con
  `docker kill`; CA-10, con un directorio de datos de prueba sin escritura, y su reintento;
  CA-11, con dos pestañas. Con `./components.sh`, los estados de `JobDataForm` y `JobPage`.
  - N-FUN-1: CA-2 y CA-4 tienen sus scenarios en `jobs` y sus tests en
    `tests/ui/test_job_page.py`; CA-10, igual; CA-9, en `job-storage` y
    `tests/integration/test_durability.py`; CA-11, en `job-storage` y los dos tests de dos
    pestañas de `tests/ui/test_job_page.py`.
  - N-FUN-2 (19/12/2026), con `./start.sh`, un directorio de datos de prueba y Google
    Chrome 156 sin interfaz a 1366 × 768, con ratón y teclado del navegador:
    - CA-2: «← Encargos» pulsado nada más escribir, sin salir antes del campo, 10 veces
      con un clic instantáneo y 10 con uno de 80 ms: la lista salió al día las 20.
    - Botón Atrás: sin interfaz no hay barra que pulsar, así que se usó `history.back()`.
      Saliendo antes del campo, o a la vez (10 veces), el cambio se guardó y la lista
      salió al día. Sin salir del campo se pierde lo escrito en él, como acepta el diseño.
    - CA-4, con solo espacios; CA-9, con `docker kill` tras salir del campo y arrancando
      de nuevo.
    - CA-10, quitando el permiso de escritura al directorio de datos: aviso, campo con lo
      escrito, aviso que sigue tras un reintento fallido y error en el registro; devuelto
      el permiso, salir del campo de la fecha sin cambiarlo quitó el aviso y guardó.
    - CA-11, con dos pestañas, y la segunda saliendo del cliente antiguo sin cambiarlo.
  - C-UI-3, C-UI-5 y C-UI-6 (19/12/2026), con `./components.sh` a 1366 × 768 sobre los
    estados de `JobDataForm` y `JobPage`: sin desplazamiento horizontal, cada campo con su
    etiqueta, sin botones, el aviso con icono y texto y los textos según la guía. «no
    guardado» está en el docstring, en el catálogo y en la guía; no hay piezas base nuevas.
  - C-UI-1 y C-UI-2: el único texto nuevo es el aviso, en castellano, y tiene sus tests
    con la fixture `user`.
  - C-APP-1, C-UI-4, P-2: `test_layers`, `test_theme` y `test_test_citations` en verde.
  - C-APP-2: `OpenJobs` no tiene operaciones nuevas; los tests de dos pestañas se hacen
    igual.
  - P-5: el diff no tiene emails ni IBAN. P-6: no hay términos del dominio nuevos.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 3. E1-H3.T3 · La fecha de comienzo se cambia en la página

- [x] 3.1 Cambiar `on_blur` por `on_commit` en `DateField`, que salta también al elegir en
  el calendario (decisión 7), y usarlo en `NewJobForm`. Tests en `tests/ui/test_base.py`
  (RF-43): salta al salir del campo y al elegir un día, con el texto ya cambiado; no salta
  mientras se escribe. En `tests/ui/test_job_list.py` (RF-43): elegir un día quita el error
  de la fecha del formulario. Se verifica con `./tests.sh` en verde.
- [x] 3.2 Hacer editable la fecha de comienzo en `JobDataForm`, con el estado «fecha no
  válida» en el catálogo. Tests en `tests/ui/test_job_page.py` (RF-7, RF-43, RNF-10),
  leyendo la base de datos: CA-3, con el proyecto y la fecha; CA-5; CA-6, con el error, el
  campo con «31/02/2027» y 05/02/2027 guardada; el error desaparece al volver a 05/02/2027;
  CA-7, sin aviso; un día elegido en el calendario se guarda sin salir del campo, y al
  quitarlo la fecha queda vacía. Añadir a la guía («Editar») la regla del calendario. Se
  verifica con `./tests.sh` en verde.
- [x] 3.3 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con
  `./start.sh` y Chrome a 1366 × 768: CA-3, CA-5, CA-6 y CA-7; elegir un día en el
  calendario y volver a abrir el encargo sin tocar nada más. Con `./components.sh`, los
  estados de `DateField`, `JobDataForm` y `NewJobForm`.
  - N-FUN-1: CA-3, CA-5, CA-6 y CA-7 tienen sus scenarios en `jobs` y sus tests en
    `tests/ui/test_job_page.py`.
  - N-FUN-2 (19/12/2026), con `./start.sh`, un directorio de datos de prueba y Google
    Chrome 156 sin interfaz a 1366 × 768, con ratón y teclado del navegador, leyendo cada
    resultado en la base de datos:
    - CA-5, sin guardarse nada mientras se escribe; CA-6, con «31/02/2027» y con una
      fecha a medias; CA-7, volviendo a la lista nada más escribir; CA-3.
    - Calendario: el día elegido queda guardado sin tocar nada más y sigue al volver a
      abrir el encargo; pulsarlo otra vez deja la fecha vacía; elegir quita el error;
      abrirlo con una fecha no válida y cerrarlo no cambia nada; elegir y volver a la
      lista al momento conserva el día.
    - En el formulario de nuevo encargo, elegir un día quita el error de la fecha.
  - C-UI-3, C-UI-5 y C-UI-6 (19/12/2026), con `./components.sh` a 1366 × 768 sobre los
    estados de `DateField`, `JobDataForm` y `NewJobForm`: sin desplazamiento horizontal,
    cada campo con su etiqueta, el error de la fecha con icono y texto y los textos según
    la guía. «fecha no válida» está en el docstring, en el catálogo y en la guía; no hay
    piezas base nuevas.
  - C-UI-1 y C-UI-2: el error de la fecha es el que ya existía, en castellano, y los
    cambios tienen sus tests con la fixture `user`.
  - C-UI-4 y P-2: `test_theme` y `test_test_citations` en verde.
  - P-5: el diff no tiene emails ni IBAN. P-6: no hay términos del dominio nuevos.
  - El test de «elegir un día quita el error» del formulario de nuevo encargo (tarea 3.1)
    ya pasaba antes del cambio: NiceGUI quita el error de un campo cuando cambia su valor.
  - P-1 se comprueba con la integración continua tras el push del ticket.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el
  push de la rama.
- En el último ticket (E1-H3.T3), `/openspec-archive-change` y el pull request de la
  historia.
