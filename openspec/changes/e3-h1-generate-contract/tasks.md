# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja
`./tests.sh` en verde. Los tests se escriben antes que el código y se ve que fallan. Cada grupo es
un ticket, en el orden de implementación de la historia; la historia va en una rama,
`e3/e3-h1-generate-contract`, con un pull request al terminar el último ticket. Las tareas de
verificación del final de cada grupo no producen commit salvo que cambien ficheros.

## 1. E3-H1.T1 · Lo que el encargo aporta a su contrato

- [x] 1.1 Añadir `GeneratedPdf` y `Job.last_pdf`, con `mark_pdf_generated(pdf)`,
  `undo_pdf_generated(previous)` e `is_locked`, y cambiar el mensaje de `JobLockedError` (design,
  decisión 1). Tests en `tests/domain/test_job.py` (RF-5, RF-40): al marcarlo queda bloqueado con la
  fecha y el nombre; no se puede marcar dos veces; deshacerlo devuelve «en preparación» y el último
  PDF que tenía, o ninguno; el mensaje no pide ponerlo en preparación. Se verifica con `./tests.sh` en verde.
- [x] 1.2 Añadir `valid_until` en `domain/calculation.py` y el nombre del fichero en
  `domain/contract.py`. Tests en `tests/domain` (RF-29, RF-23): 01/02/2027 da 03/03/2027 y
  02/02/2027, 04/03/2027; los nombres de CA-10 y CA-11, cada uno de los nueve caracteres, y 300
  letras con tilde que no pasan de 255 bytes ni parten un carácter. Se verifica con `./tests.sh` en
  verde.
- [x] 1.3 Añadir `ContractObstacle` y `Job.contract_obstacles`. Tests en `tests/domain/test_job.py`
  (RF-22): cada fila de CA-13, varias a la vez y en orden, un entregable con órdenes a 0 horas y otro
  sin órdenes, uno con horas solo en una orden a 0 €/h, que sí vale, y CA-14 con el 31/01 y el
  01/02/2027. Se verifica con `./tests.sh` en verde.
- [x] 1.4 Añadir `Contract` y `Job.contract`, con `ContractNotReadyError`. Tests en
  `tests/domain/test_contract.py` (RF-24, RF-25, RF-26, RF-29): los datos de CA-1 con el encargo de
  referencia, que se añade a `tests/reference_jobs.py`; los entregables en su orden con su nota; la
  documentación en el orden del catálogo; CA-6, con la fecha que da `contract_date` a las 00:30 de
  España; un encargo incompleto o bloqueado da su error. Se verifica con `./tests.sh` en verde.
- [x] 1.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DOM-1, C-DOM-2, C-DOM-3.
  - Comprobado el 22/12/2026, con 919 tests en `./tests.sh` y todos los commits con el ámbito
    `E3-H1.T1`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-22-adversarial-review-E3-H1.T1.md`. Los dos Major y el Minor están
      corregidos (`ee332d3`, `0c8022f`).
    - P-4: cada tarea con commit tiene el suyo (1.1 `1677395`, 1.2 `a9f82eb`, 1.3 `e9f8261` y 1.4
      `6a31af1`).
    - P-5: ni emails, ni IBAN ni firmas en el diff. P-6: los identificadores nuevos están en el
      glosario.
    - N-FUN-1: el ticket no cierra ningún criterio. N-FUN-2: se recorre al terminar la historia.
    - C-DOM-1: `tests/domain/test_layers.py` pasa. C-DOM-2: sin `float` ni redondeos nuevos. C-DOM-3:
      la fecha del contrato entra como parámetro.

## 2. E3-H1.T2 · El contrato en PDF con el texto de la plantilla

- [x] 2.1 Añadir WeasyPrint 70.0 y Jinja2 3.1.6 a `requirements.txt`, y Pango, HarfBuzz y las fuentes
  Liberation a la etapa `base` del `Dockerfile`. Test en `tests/integration` (ADR-0023): con un
  usuario arbitrario se compone un PDF mínimo y la fuente que se usa es Liberation. Test en
  `tests/domain/test_layers.py`: solo `contract_pdf` importa Jinja2 y WeasyPrint (C-CON-1). Se
  verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 2.2 Añadir `ContractPdfRenderer.compose` con la plantilla y el texto fijo, sacado del `.odt`
  con un programa (decisiones 2 y 3), y dejar pasar ese `.odt` a la etapa `test`. Tests en
  `tests/integration/test_contract_pdf.py` (RF-24, RF-25, RF-26, RF-33, RF-34): el texto coincide con
  el del `.odt` sin la cláusula «Urgencias» de las particulares; CA-1, CA-3, CA-4 y CA-8; CA-2, con
  otro diseñador y sin rastro del anterior; «García & <Hijos>» sale tal cual; un dato que falta hace
  fallar la generación (C-CON-2). Se verifica con `./tests.sh` en verde.
- [x] 2.3 Añadir `ContractPdfRenderer.render`, con el CSS y el logotipo del `.odt` sin cambios. Tests
  (RNF-4, RF-24): la comprobación de la decisión 4 con 1 y 10 entregables, notas de 140 caracteres,
  los 6 documentos y nombres de 100 caracteres, con espacios y sin ellos, y sus dos controles; el
  logotipo es el del `.odt`, está en la primera página y conserva su proporción; una dirección de
  fuera del paquete no se lee. Se verifica con `./tests.sh` en verde.
- [x] 2.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-CON-1, C-CON-2, C-CON-3, C-ENT-1, C-ENT-2,
  C-ENT-3. A mano, revisión visual de los PDF de CA-9 al lado del contrato 20240024. Si queda un
  defecto que el CSS no evita, parar: hay que revisar ADR-0023.
  - Comprobado el 22/12/2026, con 957 tests en `./tests.sh`, 16 en `./tests-browser.sh` y todos los
    commits con el ámbito `E3-H1.T2`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-22-adversarial-review-E3-H1.T2.md`. El Major está corregido (`0c6bb0d`), dos
      Minor también (`7be224c`, `acb0c03`) y el otro queda como límite (`ffd5278`).
    - P-4: cada tarea con commit tiene el suyo (2.1 `f844322`, 2.2 `cf54f5d` y 2.3 `4cc14e5`).
    - P-5: en el diff, solo emails e IBAN de ejemplo y `3dmagister@gmail.com`; ninguna firma. P-6:
      sin términos nuevos del dominio.
    - N-FUN-1: el ticket no cierra ningún criterio. N-FUN-2: se recorre al terminar la historia.
    - C-CON-1: `tests/domain/test_layers.py` pasa. C-CON-2: `test_contract_pdf.py` prueba el escapado
      y el dato que falta. C-CON-3: los tests de maquetación pasan con 1 y 10 entregables.
    - C-ENT-1: `ci.yml` no cambia. C-ENT-2: versiones exactas. C-ENT-3: no cambia cómo se arranca ni
      cómo se prueba.
    - Revisión visual: el agente comparó a baja resolución los PDF de CA-9, con 1 y 10 entregables, y
      el del encargo de referencia con el contrato 20240024: sin texto fuera de los márgenes, sin
      títulos solos y con la misma estructura.

## 3. E3-H1.T3 · Guardar la fecha y el nombre del último PDF

- [x] 3.1 Añadir la migración 6 y guardar y leer `last_pdf` en los dos repositorios (decisión 5), y
  hacer que el constructor de `Job` rechace «PDF generado» sin PDF (decisión 1), con su test en
  `tests/domain/test_job.py`. Tests en `tests/integration/test_migrations.py` y `test_job_repository.py` (RF-5, RNF-7, ADR-0019):
  desde la versión 5 se conservan los datos y queda la copia; la fecha y el nombre se recuperan al
  abrir y al listar, en memoria y en SQLite, y con un repositorio nuevo sobre la misma base de datos;
  sin PDF, ninguno. El test que hoy comprueba que la fecha no se guarda pasa a comprobar lo
  contrario. Se verifica con `./tests.sh` en verde.
- [x] 3.2 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DAT-1, C-DAT-2.
  - Comprobado el 22/12/2026, con 965 tests en `./tests.sh`, 16 en `./tests-browser.sh` y todos los
    commits con el ámbito `E3-H1.T3`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en
      `reports/2026-12-22-adversarial-review-E3-H1.T3.md`. Los dos Minor están corregidos
      (`7991e8c`, `ae49bd2`).
    - P-4: cada tarea con commit tiene el suyo (3.1 `7e3863c`).
    - P-5: ni emails, ni IBAN ni firmas en el diff. P-6: sin términos nuevos del dominio.
    - N-FUN-1: el ticket no cierra ningún criterio. N-FUN-2: se recorre al terminar la historia.
    - C-DAT-1: migración 6 nueva, probada desde la versión 5 con su copia previa. C-DAT-2: los tests
      del último PDF pasan en memoria y en SQLite.

## 4. E3-H1.T4 · Generar el contrato y dejarlo en el directorio de salida

- [x] 4.1 Añadir `ContractNotSavedError` y `ContractFolder` (decisión 6). Tests en
  `tests/integration/test_contract_folder.py` (RF-23, ADR-0023): el fichero queda entero, con su
  nombre y los permisos normales, y sin temporales; sustituye al que tenía el mismo nombre; borra el
  anterior con otro nombre, y si ya no está, no falla; un fallo al escribir, al sustituir o al borrar
  da `ContractNotSavedError`, y el definitivo nunca queda a medias. Se verifica con `./tests.sh` en
  verde.
- [x] 4.2 Añadir `OpenJobs.generate_contract` y `OpenJobs.contract_obstacles` (decisión 6). Tests en
  `tests/integration/test_open_jobs.py` (RF-22, RF-23, RF-29, RF-40): deja el PDF y bloquea el
  encargo, también leído con un repositorio nuevo; la fecha es la de España con el reloj a las 23:30
  UTC; un encargo incompleto no escribe nada; con un fallo en cada paso, el encargo sigue en
  preparación para otra pestaña y en disco, y se puede volver a generar; con dos pestañas, la segunda
  no cambia el encargo ni el PDF (C-APP-2). En `test_durability.py`, `SIGKILL` después de generar. Se
  verifica con `./tests.sh` en verde.
- [x] 4.3 Pasar `CONTRACTMAKER_OUTPUT_DIR` en `start.sh` y crear en `main.py` la carpeta y el que
  compone el PDF; sin la variable, un directorio temporal y un aviso. Las fixtures de `tests/ui` y
  `tests/browser` ganan un directorio de salida. Tests en `tests/integration/test_start_script.py` y
  `test_startup.py` (RF-23, ADR-0015). Poner al día la §1.4 del `README.md` si cambia lo que dice de
  la salida. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 4.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-APP-1, C-APP-2, C-ENT-1, C-ENT-2, C-ENT-3.
  - Comprobado el 23/12/2026, con 995 tests en `./tests.sh`, 16 en `./tests-browser.sh` y todos los
    commits con el ámbito `E3-H1.T4`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS WITH GAPS; informe en
      `reports/2026-12-23-adversarial-review-E3-H1.T4.md`. Los dos Major están corregidos
      (`4c185a2`, `efb182a`), un Minor también (`d923074`) y el otro queda para T5.
    - P-4: cada tarea con commit tiene el suyo (4.1 `fd1126c`, 4.2 `618aac0` y 4.3 `c97ee6b`).
    - P-5: en el diff, solo el email y el IBAN de ejemplo; ninguna firma. P-6: sin términos nuevos
      del dominio.
    - N-FUN-1: el ticket no cierra ningún criterio. N-FUN-2: se recorre al terminar la historia.
    - C-APP-1: `tests/domain/test_layers.py` pasa. C-APP-2: `test_open_jobs.py` prueba la generación
      con dos pestañas.
    - C-ENT-1: `ci.yml` no cambia. C-ENT-2: sin dependencias nuevas. C-ENT-3: `start.sh` pasa el
      directorio de salida; la §1.4 del `README.md` y «Comandos» de `CLAUDE.md` ya lo describen.

## 5. E3-H1.T5 · Generar el contrato desde la página

- [x] 5.1 Añadir `PageFields` y registrar en él los campos de la página (decisión 7), sin cambiar lo
  que hacen al salir de ellos. Tests en `tests/ui/test_page_fields.py` y `test_job_page.py` (RNF-7,
  RF-22): solo se toman los campos con algo pendiente; un dato no válido sigue pendiente; una fila
  borrada deja de contar. Se verifica con `./tests.sh` en verde.
- [x] 5.2 Añadir `ContractGeneration` a la página, con el botón, la notificación y los avisos de que
  no se ha podido guardar, y volver a pintar la página al generar (decisiones 8 y 9). Un encargo
  incompleto o con un dato no válido da un aviso sin detalle. Tests en
  `tests/ui/test_contract_generation.py` (RF-22 a RF-26, RF-29, RF-33, RF-34, RF-36, RNF-10): CA-1 a
  CA-12 y CA-19 desde la página, sin campos para la fecha, la validez ni el texto, y sin forma de
  enviarlo; el fallo de cada directorio deja el encargo editable, y se puede volver a intentar; unas
  horas escritas sin salir del campo salen en el contrato. Se verifica con `./tests.sh` en verde.
- [x] 5.3 Añadir los estados al catálogo y, con la aprobación del usuario, el componente y el patrón de
  tomar lo pendiente a la guía de interfaz (C-UI-5). Tests en `tests/browser` (RF-22, RNF-7, RNF-9,
  ADR-0021): escribir horas y pulsar «Generar contrato» sin salir del campo, con el ratón y con el
  teclado; la página no se desplaza en horizontal. Se verifica con `./tests.sh` y
  `./tests-browser.sh` en verde.
- [x] 5.4 Contar en `OpenJobs` los cambios de cada encargo y, si la página está atrasada al generar,
  volver a pintarla y avisar sin generar (decisión 7). Añadir el estado al catálogo y a la guía de
  interfaz. Tests en `tests/ui/test_contract_generation.py` (RF-22): un cambio en otra ventana impide
  generar y el segundo intento genera; lo escrito sin salir se guarda antes; los cambios de la
  propia página no la dejan atrasada. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 5.5 No volver a pintar una página atrasada mientras tenga un dato no válido (decisión 7).
  Test en `tests/ui/test_contract_generation.py` (RF-22): se avisa de que no se puede generar y el
  campo conserva lo escrito. Se verifica con `./tests.sh` en verde.
- [x] 5.6 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6, y la condición propia: generar un
  PDF de madrugada, hora de España, lleva esa fecha y es del usuario del equipo; después, quitar la
  nota «Comprobación técnica que viene de I0» del README de E3. A mano, con `./start.sh` y Chrome a
  1366 × 768: CA-1 a CA-12 y CA-19, abriendo los PDF.
  - Comprobado el 23/12/2026, con 1036 tests en `./tests.sh`, 20 en `./tests-browser.sh` y todos los
    commits con el ámbito `E3-H1.T5`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: revisión adversarial en dos pasadas, PASS WITH GAPS, con todos los hallazgos resueltos
      (`reports/2026-12-23-adversarial-review-E3-H1.T5.md`).
    - P-4: cada tarea con código tiene su commit (5.1 `2211650`, 5.2 `65d9e81`, 5.3 `da53cf6` y
      `9e1a3f6`, 5.4 `1043d05`, 5.5 `16d2c25`).
    - P-5: en el diff, solo emails e IBAN de ejemplo; ninguna firma. P-6: sin términos nuevos del
      dominio.
    - N-FUN-1: cierra CA-1 a CA-12 y CA-19, cada uno con su scenario y su test en
      `tests/ui/test_contract_generation.py`.
    - N-FUN-2: recorridos por el agente con Chromium automatizado (Playwright), no a mano con Chrome,
      contra `./start.sh` a 1366 × 768 y con directorios temporales, abriendo los PDF. Sin errores de
      consola. También el caso de las dos ventanas.
    - C-UI-1: textos en castellano, con importes y fechas en su formato. C-UI-2:
      `ContractGeneration` se prueba con la fixture `user`. C-UI-3: sin desplazamiento horizontal, en
      `tests/browser` y en el recorrido. C-UI-4: `tests/ui/test_theme.py` pasa. C-UI-5:
      docstring, catálogo y guía de interfaz al día. C-UI-6: lista revisada sobre los tres estados
      de `ContractGeneration`.
    - Condición propia: generados a las 02:27 de España (01:27 UTC), los PDF llevan el 23/12/2026 y
      son del usuario y del grupo del equipo (1000:1000). A esa hora la fecha UTC es la misma; que
      manda la de España lo prueba CA-6 con el reloj fijado. La nota de I0 está quitada del README de
      E3 (`29c5b02`).

## 6. E3-H1.T6 · Decir por qué no se puede generar

- [x] 6.1 Decir en el aviso todo lo que falta en el encargo, con `Notice.set_text`, y ponerlo al día al
  cambiarlo (decisión 8). Tests en `tests/ui/test_contract_generation.py` (RF-22): cada fila de CA-13,
  con el texto exacto; CA-14; dos entregables iguales sin nota se distinguen; el aviso no sale antes
  del primer intento, mengua al completar y desaparece. Se verifica con `./tests.sh` en verde.
- [x] 6.2 Añadir al aviso los datos no válidos que hay en pantalla (decisiones 7 y 8). Tests (RF-22,
  RF-43, RF-14): CA-15 con la fecha y con las horas, habiendo salido del campo y sin salir; un dato no
  válido junto a otro que falta; el no válido no se nombra además como que falta; el aviso desaparece
  al corregirlo, también al valor que tenía, y al quitar esa orden o ese entregable. Se verifica con
  `./tests.sh` en verde.
- [x] 6.3 Añadir el estado «falta algo» al catálogo y, con la aprobación del usuario, el aviso de lo que
  impide generar a la guía de interfaz (C-UI-5). Se verifica con `./tests.sh` en verde.
- [x] 6.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6. A mano, con `./start.sh` y Chrome a
  1366 × 768: CA-13 a CA-15.
  - Comprobado el 23/12/2026, con 1068 tests en `./tests.sh`, 22 en `./tests-browser.sh` y todos los
    commits con el ámbito `E3-H1.T6`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: revisión adversarial en una pasada, PASS WITH GAPS, con el Major y cuatro Minor
      corregidos y un Minor aceptado como límite
      (`reports/2026-12-23-adversarial-review-E3-H1.T6.md`).
    - P-4: cada tarea tiene su commit (6.1 `e245a19`, 6.2 `b58b58b`, 6.3 `422a3c6` y `0d832f3`).
    - P-5: el diff no añade emails, IBAN ni firmas. P-6: sin términos nuevos del dominio.
    - N-FUN-1: cierra CA-13, CA-14 y CA-15, cada uno con su scenario y su test en
      `tests/ui/test_contract_generation.py`.
    - N-FUN-2: recorridos por el agente con Chromium automatizado (Playwright), no a mano con Chrome,
      contra `./start.sh` a 1366 × 768 y con directorios temporales. Sin errores de consola. Fue
      antes de los arreglos de la revisión, que cubren sus tests.
    - C-UI-1: textos en castellano, con las fechas en su formato. C-UI-2: el aviso se prueba con la
      fixture `user`. C-UI-3: sin desplazamiento horizontal, en el recorrido y, con una nota de una
      sola palabra larga, en `tests/browser`. C-UI-4: `tests/ui/test_theme.py` pasa. C-UI-5:
      docstrings, catálogo y guía de interfaz al día. C-UI-6: lista revisada sobre el estado «falta
      algo», en una captura a 1366 × 768.

## 7. E3-H1.T7 · El encargo con «PDF generado», en solo lectura

- [x] 7.1 Añadir el estado «solo lectura» a `DateField` y `HoursField`, y pintar en solo lectura los
  datos, los entregables con sus órdenes y la documentación (decisión 9). Tests en `tests/ui` (RF-7,
  RF-40): cada componente bloqueado muestra sus datos, sin botones ni desplegables; salir de un campo
  no guarda. Se verifica con `./tests.sh` en verde.
- [x] 7.2 Añadir a `JobPage` el aviso «PDF generado el dd/mm/aaaa.». Tests en
  `tests/ui/test_job_page.py` (RF-5, RF-40): CA-17, recorriendo todos los elementos de la página que
  admiten un cambio; al generar, la misma página pasa a solo lectura; CA-16, generando y leyendo la
  lista con una herramienta nueva sobre los mismos datos. Se verifica con `./tests.sh` en verde.
- [x] 7.3 Añadir `JobSaver.unless_locked` y usarlo en todos los manejadores que cambian el encargo
  (decisión 9). Tests en `tests/ui/test_job_page.py`, con dos ventanas pintadas antes de generar
  (RF-40, RNF-7): CA-18 con cada tipo de cambio (cliente, proyecto, fecha, nota, horas, añadir y quitar
  un entregable, también al confirmar, añadir y quitar una orden, marcar y desmarcar un documento) y
  con «Generar contrato»; ni el encargo ni el PDF cambian y sale el aviso. Se verifica con
  `./tests.sh` en verde.
- [x] 7.4 Añadir los estados al catálogo y, con la aprobación del usuario, las casillas en solo lectura a
  la guía de interfaz (C-UI-5). Tests en `tests/browser` (RF-40, RNF-9, ADR-0021): en Chrome, ni el
  ratón ni el teclado cambian un campo o una casilla de un encargo bloqueado, y la página no se
  desplaza en horizontal. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 7.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6, y la condición propia: quitar del
  README de E3 las notas «Pendiente de» E1-H2, E1-H3, E1-H4, E1-H5 y E2-H1. A mano, con `./start.sh` y
  Chrome a 1366 × 768: CA-16, con un cierre forzado, CA-17 y CA-18; y la historia entera de punta a
  punta.
  - Comprobado el 23/12/2026, con 1095 tests en `./tests.sh`, 23 en `./tests-browser.sh` y todos los
    commits con el ámbito `E3-H1.T7`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: revisión adversarial en una pasada, PASS WITH GAPS, con el Major y los dos Minor
      corregidos (`reports/2026-12-23-adversarial-review-E3-H1.T7.md`).
    - P-4: cada tarea tiene su commit (7.1 `5f49bec`, 7.2 `1838f54`, 7.3 `9c527fd`, 7.4 `4d895ec` y
      `90d586e`).
    - P-5: el diff no añade emails, IBAN ni firmas. P-6: sin términos nuevos del dominio.
    - N-FUN-1: cierra CA-16, CA-17 y CA-18, cada uno con su scenario y sus tests en `tests/ui`.
    - N-FUN-2: recorridos por el agente con Chromium automatizado (Playwright), no a mano con Chrome,
      contra `./start.sh` a 1366 × 768 y con directorios temporales: CA-16 con un cierre forzado,
      CA-17, CA-18 y la historia de punta a punta. Sin errores de consola. Fue antes de los arreglos
      de la revisión, que cubren sus tests.
    - C-UI-1: textos en castellano, con las fechas en su formato. C-UI-2: el bloqueo y su aviso se
      prueban con la fixture `user`. C-UI-3: sin desplazamiento horizontal, en el recorrido y en
      `tests/browser`. C-UI-4: `tests/ui/test_theme.py` pasa. C-UI-5: docstrings, catálogo y guía de
      interfaz al día. C-UI-6: lista revisada sobre los siete estados del catálogo que toca el
      ticket, en capturas a 1366 × 768.
    - Condición propia: el README de E3 ya no tiene las notas «Pendiente de» E1-H2, E1-H3, E1-H4,
      E1-H5 y E2-H1 (`f8cb714`).
