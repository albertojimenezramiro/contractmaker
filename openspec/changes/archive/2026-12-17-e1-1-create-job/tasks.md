# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como
ámbito) que deja `./tests.sh` en verde. Los tests se escriben antes que el código y se ve
que fallan. Cada grupo es un ticket, con su rama y su pull request, en el orden de
implementación de la historia; las tareas de verificación del final de cada grupo no
producen commit salvo que cambien ficheros.

## 1. E1-1.1 · El encargo nace con cliente, proyecto y fecha de comienzo

- [x] 1.1 Añadir `contractmaker/domain/formats.py` (`parse_date`, `format_date`,
  `InvalidDateError`) con `tests/domain/test_formats.py` (RF-43): «05/02/2027» y
  «13/02/2027» son el 5 y el 13 de febrero; «29/02/2028» se acepta y «29/02/2027»,
  «31/02/2027», «mañana», «5/2/2027» y «2027-02-05» se rechazan con «La fecha no existe.
  Escríbela como dd/mm/aaaa»; «» y «   » dan `None`; « 05/02/2027 » se acepta;
  «01/12/2026» se acepta (CA-13); `format_date(parse_date(texto)) == texto`. Se verifica
  con `./tests.sh` en verde.
- [x] 1.2 Añadir a `Job` la fecha de comienzo (`start_date`, `set_start_date`) y quitar
  los espacios de los extremos del cliente y del proyecto, en el constructor y en los
  setters, con `tests/domain/test_job.py` (RF-1, RF-40): un encargo nuevo no tiene
  fecha; un cliente y un proyecto de solo espacios quedan vacíos (CA-5); «  Interiorismos
  García » queda «Interiorismos García», y «Reforma  para baño estrecho » conserva el
  espacio doble de dentro; también con los setters; cambiar la fecha de un encargo con «PDF generado» lanza
  `JobLockedError` y no la cambia, y se acepta tras `reopen()`; `start_date` no se puede
  asignar saltándose el bloqueo. Se verifica con `./tests.sh` en verde.
- [x] 1.3 Cambiar `OpenJobs.create()` a `create(client_name, project_name, start_date)`
  y su llamada en `NewJobForm` (proyecto vacío y sin fecha, de momento), con
  `tests/integration/test_open_jobs.py` (RF-1, RF-2): el encargo creado con los tres
  datos los tiene (CA-1); con el último encargo 20260032 y el reloj en 31/12/2026 23:30
  UTC (01/01/2027 00:30 en España), el nuevo es el 20270033 (CA-8). Se verifica con
  `./tests.sh` en verde.
- [x] 1.4 Añadir `JobNotSavedError` a `contractmaker/domain/job.py` y declararla en los
  docstrings de `add()` y `save()` de `JobRepository`, con un test en
  `tests/integration/test_open_jobs.py` (RNF-7) sobre un repositorio en memoria cuyo
  `add()` la lanza: `create()` la deja pasar, el encargo no está en `list_jobs()` y, con
  el repositorio ya sano, el siguiente encargo recibe el mismo número. Se verifica con
  `./tests.sh` en verde.
- [x] 1.5 Enlazar los criterios de numeración que ya se cumplen: añadir a
  `test_next_contract_number` (`tests/domain/test_calculation.py`) los casos 20260031 →
  20260032 en 2026 (CA-6) y 20260032 → 20270033 en 2027 (CA-7), y llevar
  `test_two_users_get_different_consecutive_numbers` (`tests/ui/test_job_list.py`) al
  caso de CA-11, con el encargo 20260040 ya creado y los dos nuevos 20260041 y 20260042
  (RF-2). Se verifica con `./tests.sh` en verde.
- [x] 1.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DOM-1, C-DOM-2, C-DOM-3,
  C-APP-1, C-APP-2.
  - N-FUN-2 (17/12/2026): CA-6 y CA-11 recorridos a mano con `./start.sh` desde el
    encargo 20260031 y dos pestañas (20260032 y 20260033). CA-7 y CA-8 dependen del año
    y de la medianoche en España y no se pueden recorrer a mano con el reloj real; el
    usuario acepta que los cubran los tests con reloj fijo (`test_next_contract_number`
    y `test_the_year_of_a_new_job_is_the_one_in_spain`).
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 2. E1-1.4 · Tema y catálogo de estados

- [x] 2.1 Añadir `contractmaker/ui/theme.py` (paleta, `apply_theme()` con `app.colors()`
  y `default_props()`) y `tests/ui/test_theme.py` (ADR-0017): tras `apply_theme()`, los
  cinco colores semánticos tienen los valores de la guía, y un campo, un botón y una
  tabla creados sin indicar su aspecto llevan `outlined dense`, `no-caps unelevated` y
  `flat bordered dense`; el buscador de colores encuentra `#b3261e`, `rgb(0, 0, 0)` y
  `text-red-500` en un texto de ejemplo, con su línea, y no encuentra `text-negative`; y
  ningún fichero de `contractmaker/ui/` ni de `dev/`, salvo `theme.py`, tiene colores
  (C-UI-4). Se verifica con `./tests.sh` en verde.
- [x] 2.2 Añadir `dev/component_catalog.py` con los estados de `HomePage` (normal, modo
  de demostración), `NewJobForm` (vacío) y `JobList` (sin encargos, con encargos, nombre
  largo), con el tema, datos fijos y `InMemoryJobRepository`; listar esos estados en el
  docstring de cada componente; copiar `dev/` solo en la etapa `test` del `Dockerfile`; y
  añadir `tests/ui/test_component_catalog.py` (ADR-0017), que abre el índice y cada
  estado y nombra el componente y el estado si alguno falla. Lo primero es comprobar que
  la marca `nicegui_main_file` funciona con la fixture `user` del proyecto; si no, se
  aplica el plan B de `design.md` (decisión 7) y se anota aquí. Se verifica con
  `./tests.sh` en verde y viendo fallar el test al romper a propósito un estado.
- [x] 2.3 Añadir `components.sh` (construye la etapa `test`, avisa de que son datos
  fijos y arranca el catálogo publicado en `127.0.0.1:8081`) con
  `tests/integration/test_components_script.py` (ADR-0017, ADR-0013), con el `docker`
  falso de `test_start_script.py`: construye la etapa `test`, publica solo en
  `127.0.0.1:8081` y avisa de los datos fijos; documentarlo en la §1.4 del `README.md` y
  en «Comandos» de `CLAUDE.md`, y apuntar a la guía de interfaz en «Dónde está cada
  cosa» de `CLAUDE.md`. Se verifica con `./tests.sh` en verde y abriendo
  `http://localhost:8081` tras `./components.sh`.
- [x] 2.4 Añadir a `tests.sh`, tras la prueba de humo, la comprobación de que `/app/dev`
  no existe en la imagen de producción, con un mensaje si existe (ADR-0017). Se verifica
  con `./tests.sh` en verde y viendo que la misma comprobación falla contra la imagen
  `contractmaker:test`, que sí lo tiene.
- [x] 2.5 Verificar DoD P-1 a P-6, N-HAB-1, N-HAB-2, C-UI-2, C-UI-4, C-UI-5, C-ENT-1,
  C-ENT-2, C-ENT-3, y que `./components.sh` arranca desde un clon limpio.
  - La marca `nicegui_main_file` funciona con la fixture `user` del proyecto: no hizo
    falta el plan B de la decisión 7.
  - 17/12/2026: desde un clon limpio de la rama, `./components.sh` arranca y el índice y
    los estados responden 200 en `http://localhost:8081`.
  - C-ENT-3: la §1.4 del `README.md` y «Comandos» de `CLAUDE.md` incluyen
    `./components.sh`, y «Comprobaciones» dice que `tests.sh` comprueba que la imagen de
    producción no lleva el catálogo.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 3. E1-1.2 · Guardar la fecha de comienzo

- [x] 3.1 Añadir la migración 2 (`start_date TEXT`, que admite `NULL`) a
  `contractmaker/persistence/migrations.py`, con `tests/integration/test_migrations.py`
  (RF-4): una base nueva queda en la versión 2 sin copia; una base en la versión 1 con el
  encargo 20260025 de «Interiorismos García» y «Reforma para baño estrecho» deja la copia
  en la versión 1, pasa a la 2 y conserva el encargo con la fecha vacía. Se verifica con
  `./tests.sh` en verde.
- [x] 3.2 Guardar y leer la fecha en `SqliteJobRepository` (texto ISO) y copiarla en
  `InMemoryJobRepository`, con tests comunes a las dos implementaciones en
  `tests/integration/test_job_repository.py` (RF-4): un encargo añadido con fecha y sin
  ella la conserva al obtenerlo y al listarlo; cambiar la fecha de 05/02/2027 a
  13/02/2027 y guardar la conserva, y vaciarla y guardar la deja vacía. Se verifica con
  `./tests.sh` en verde.
- [x] 3.3 Llevar `tests/integration/test_durability.py` al caso de CA-9: el proceso hijo
  crea el 20260025 de «Interiorismos García», «Reforma para baño estrecho» y 05/02/2027;
  tras `SIGKILL`, el encargo está con los tres datos (RNF-7, RF-4). Se verifica con el
  test diez veces seguidas
  (`for i in $(seq 10); do ./tests.sh tests/integration/test_durability.py || break; done`)
  y `./tests.sh` en verde.
- [x] 3.4 Traducir en `SqliteJobRepository.add()` y `save()` los errores de escritura a
  `JobNotSavedError`, con tests en `tests/integration/test_job_repository.py` (RNF-7)
  sobre una conexión con `PRAGMA query_only=ON`: crear lanza `JobNotSavedError` y en la
  base de datos solo está el encargo que ya había; guardar un cambio de cliente lanza
  `JobNotSavedError` y el cliente guardado no cambia; el mensaje no contiene el texto de
  SQLite; una restricción rota que no es el número repetido sigue sin traducirse. Se
  verifica con `./tests.sh` en verde.
- [x] 3.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DAT-1, C-DAT-2.
  - N-FUN-2, 17/12/2026, con `./start.sh` y un directorio de datos de prueba: una base
    de la versión 1 creada con `main` (20260025 de «Interiorismos García») pasa a la
    versión 2 con la copia `contractmaker-v1-…` y conserva el encargo con la fecha
    vacía; tras crear el 20260026 de «Óscar Armendía Pérez» y `docker kill`, al volver a
    arrancar están los dos.
  - La pantalla aún no pide la fecha: el usuario acepta recorrer a mano la fecha de CA-9
    y el fallo de escritura en E1-1.3 (comprobaciones de CA-1 y CA-10). La fecha tras un
    cierre forzado la cubre `test_saved_job_survives_sigkill`.
  - El test de cierre forzado crea el encargo con los tres datos, como CA-9, y ya no pasa
    por `save()`: las dos operaciones escriben con una sola sentencia en autocommit.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## 4. E1-1.3 · Crear el encargo con los tres datos desde la pantalla

- [x] 4.1 Añadir `Notice` a `contractmaker/ui/base.py`, con sus estados en el catálogo
  (uno por tono, texto largo) y `tests/ui/test_base.py` (RNF-2): muestra su texto con el
  tono pedido, se oculta y se vuelve a mostrar. Se verifica con `./tests.sh` en verde.
- [x] 4.2 Añadir `DateField` a `contractmaker/ui/base.py` (máscara `##/##/####`,
  calendario en un menú con `mask="DD/MM/YYYY"`, error debajo del campo), con sus
  estados en el catálogo (vacía, con fecha, no válida) y tests en `tests/ui/test_base.py`
  (RF-43, RNF-10): elegir el 5 de febrero de 2027 en el calendario escribe «05/02/2027»;
  mostrar el error lo deja debajo del campo y conserva lo escrito; ocultarlo lo quita; y
  un test en `tests/ui/test_theme.py` (ADR-0017): con el tema aplicado, el campo de
  `DateField` tiene el mismo aspecto por defecto que los demás campos (`outlined dense`).
  Se verifica con `./tests.sh` en verde.
- [x] 4.3 Rehacer `NewJobForm` con «Cliente», «Proyecto» y «Fecha de comienzo», la
  validación de la fecha y la notificación «Encargo 20260025 creado», con sus estados en
  el docstring y en el catálogo (vacío, fecha no válida) y tests en
  `tests/ui/test_job_list.py` (RF-1, RF-2, RF-43): CA-1, CA-2, CA-3, CA-4, CA-5; al
  salir del campo con «31/02/2027» aparece el error sin pulsar el botón, y al salir con
  una fecha válida o vacía desaparece; CA-12
  con «31/02/2027» y con «mañana», sin crear nada, y después con «28/02/2027», que lo
  crea y quita el error; CA-13 con «01/12/2026»; los tres campos quedan vacíos tras
  crear. Se verifica con `./tests.sh` en verde.
- [x] 4.4 Mostrar en `NewJobForm` el `Notice` negativo si el encargo no se ha guardado,
  con el estado «no guardado» en el catálogo y un test en `tests/ui/test_job_list.py`
  (RNF-7) que sustituye `SqliteJobRepository.add()` por uno que lanza
  `JobNotSavedError`: CA-10, con el aviso, la lista sin el encargo y el cliente aún en
  su campo; y, tras un intento que va bien, el aviso desaparece. Quitar la nota
  «Pendiente de I0» de `docs/backlog/E1-crear-encargo/README.md`. Se verifica con
  `./tests.sh` en verde.
- [x] 4.5 Aplicar el tema en la herramienta (`setup()` llama a `apply_theme()`) y mostrar
  el aviso del modo de demostración con `Notice` `warning`, con tests en `tests/ui`
  (ADR-0017, RNF-7): la página de inicio tiene los colores del tema y el aviso del modo
  de demostración sigue con su texto. Se verifica con `./tests.sh` en verde.
- [x] 4.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6, y a mano con
  `./start.sh`: CA-10 con un directorio de datos sin permiso de escritura, y CA-9 con la
  fecha, creando un encargo con los tres datos, matando la herramienta con
  `docker kill contractmaker` y comprobando al volver a arrancar que conserva la fecha
  05/02/2027.
  - 17/12/2026, C-UI-3, C-UI-5 y C-UI-6 con `./components.sh` a 1366 × 768: los estados
    de `Notice`, `DateField`, `NewJobForm` y `HomePage` pasan la lista de revisión
    manual; el calendario sale en castellano y escribe «dd/mm/aaaa». El usuario aprueba
    `DateField` y `Notice`.
  - 17/12/2026, N-FUN-2 con `./start.sh` y un directorio de datos de prueba: CA-1 a CA-5,
    el error al salir del campo, CA-12 y CA-13 crean del 20260025 al 20260031 con los
    datos y las fechas esperados. Tras `docker kill`, el 20260031 conserva la fecha
    05/02/2027 (CA-9). Sin permiso de escritura, crear muestra el aviso, conserva el
    cliente y no lista el encargo; el registro tiene el `OperationalError` encadenado. Al
    devolver el permiso, el aviso desaparece y se crea el 20260032 (CA-10).
  - El fallo al guardar se registra como `WARNING`, con la excepción: la herramienta ya lo
    ha atendido y avisado al diseñador, y la simulación de NiceGUI da por fallido un test
    con un registro `ERROR`.
  - P-3 se cumple con `/adversarial-review`, después de `/openspec-verify-change`.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el
  pull request.
- En el último ticket (E1-1.3), `/openspec-archive-change` antes del pull request.
- El pull request de E1-1.3 no se fusiona en `main` antes que el de E1-1.2: hasta
  entonces, la fecha de comienzo no se guarda.
