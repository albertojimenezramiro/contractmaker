# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja
`./tests.sh` en verde. Los tests se escriben antes que el código y se ve que fallan. Cada grupo es un
ticket, en el orden de implementación de la historia; la historia va en una rama,
`e3/e3-h3-signed-contract`, con un pull request al terminar el último ticket. Las tareas de verificación
del final de cada grupo no producen commit salvo que cambien ficheros.

La rama sale de `e3/e3-h2-price-breakdown`. Lo que falta de E3-H1, de E3-H2 y de `main` se trae con un
merge, nunca con un rebase de esta rama una vez subida: E3-H1.T6, antes de empezar el grupo 1; E3-H1.T5 y
E3-H2.T1, antes de la tarea 2.3; las dos historias terminadas, antes del grupo 3.

## 1. E3-H3.T1 · No generar el contrato sin una firma válida

- [x] 1.1 Añadir `is_complete_png` e `is_16_bit_grayscale` en `configuration/png.py` (design, decisión 1).
  Tests en `tests/integration/test_png.py` (RF-30), con WeasyPrint importado: acepta la firma de ejemplo, los
  tres tamaños de CA-6 y un PNG con paleta, en grises y sin transparencia; rechaza uno vacío, un texto, un
  JPG, uno cortado a la mitad, sin su último bloque y sin su último byte, uno con un byte de la imagen
  cambiado y uno con ancho cero. De los completos, solo son grises de 16 bits los de profundidad 16 y tipo de
  color 0, con y sin color transparente: no lo son los de grises de 8 bits, los de color de 16 bits ni los de
  grises de 16 bits con canal alfa. Se verifica con `./tests.sh` en verde.
- [x] 1.2 Añadir `SignatureProblem`, `Designer.contract_obstacles` y los tres motivos de `ObstacleReason`, y
  hacer que el cargador distinga la firma que falta de la que no es válida y de la que está en grises de 16
  bits, cada una con su aviso al arrancar (decisión 2). Tests en `tests/domain` (RF-30): cada problema da su
  motivo, y una firma, ninguno. Tests en `tests/integration/test_configuration.py` y `test_startup.py` (RF-30,
  RF-33): los tres scenarios de `configuration`; los tres avisos dicen que hay que reiniciar; nunca se toma la
  firma de ejemplo; un `firma.png` que no se puede leer sigue sin dejar arrancar. Cambiar los tests que usan
  un texto como firma. Poner al día `README.md`, con la aprobación del usuario. Se verifica con `./tests.sh`
  en verde.
- [x] 1.3 Pasar el `Designer` a `OpenJobs` y juntar sus obstáculos con los del encargo, y añadir a
  `ContractGeneration` las tres frases (decisión 3). Tests en `tests/integration/test_open_jobs.py` (RF-30,
  RF-22): con cada problema no se escribe ningún PDF y el encargo sigue en preparación, también leído con un
  repositorio nuevo; los motivos del encargo y el de la firma salen juntos y en orden; un encargo bloqueado da
  `JobLockedError`. Tests en `tests/ui/test_contract_generation.py` (RF-30, RF-22, RNF-10), con un directorio
  de configuración propio: CA-3, los tres ficheros de CA-4, una firma en grises de 16 bits y CA-5, con el
  texto exacto; al completar el encargo, el aviso se queda solo con la firma. Se verifica con `./tests.sh` en
  verde.
- [x] 1.4 Añadir el estado «falta la firma» de `ContractGeneration` a su docstring, al catálogo de estados
  y, con la aprobación del usuario, a la guía de interfaz (C-UI-5). Se verifica con `./tests.sh` en verde.
- [x] 1.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-CFG-1, C-CFG-2, C-DOM-1, C-DOM-2, C-DOM-3, C-APP-1,
  C-APP-2, C-UI-1 a C-UI-6, y la condición propia: quitar la nota «Pendiente de I0» (AR-6) del README de
  E3. A mano, con `./start.sh`, un directorio de configuración propio y Chrome a 1366 × 768: CA-3, CA-4,
  CA-5 y una firma en grises de 16 bits.
  - A la vista (24/12/2026), con `./start.sh`, un directorio de configuración propio y Chromium
    automatizado con Playwright, no a mano con Chrome, a 1366 × 768 y sobre directorios temporales:
    CA-3, los tres ficheros de CA-4, una firma en grises de 16 bits y CA-5. En todos, el aviso de la
    página y el del arranque dicen lo que toca, el encargo sigue en preparación, no aparece ningún PDF
    y no hay desplazamiento horizontal. Al marcar un documento en CA-5, el aviso se queda solo con la
    firma. El estado «falta la firma» del catálogo se ha revisado con la lista de la §7 de la guía.
  - `./tests.sh`, 1202 tests y prueba de humo en verde; `./tests-browser.sh`, 23 en verde.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2, C-CFG-1, C-CFG-2, C-DOM-1 a C-DOM-3, C-APP-1, C-APP-2 y
    C-UI-1 a C-UI-6 cumplen; C-CFG-2 no pide nada, porque no hay ningún valor nuevo. P-1 se mira en la
    integración continua tras el push. La revisión adversarial está en
    `reports/2026-12-24-adversarial-review-E3-H3.T1.md`; con sus correcciones, `./tests.sh` da 1221 tests en
    verde. La nota
    «Pendiente de I0» (AR-6) está quitada del README de E3.

## 2. E3-H3.T2 · La firma en el apartado «Conformidad»

- [x] 2.1 Mostrar la firma encima del nombre del diseñador, con su dirección propia y su hueco (decisiones 4
  y 5). Tests en `tests/integration/test_contract_pdf.py` (RF-30, RF-33, RNF-4; decisión 7): la firma de
  ejemplo y otra distinta salen en la mitad del diseñador, encima de su nombre, y no en la del cliente;
  los tres tamaños de CA-6 conservan sus proporciones, no pasan del hueco ni de los márgenes y no se
  solapan con ningún texto, también con un cliente de 100 letras; una firma pequeña no se amplía; sin
  firma, la generación falla (C-CON-2); los tests que comprueban que no se lee nada de fuera del paquete
  siguen en verde. Se verifica con `./tests.sh` en verde.
- [x] 2.2 Mantener «Conformidad» en una sola página (decisión 6). Tests en
  `tests/integration/test_contract_pdf.py` (RNF-4): de 1 a 10 entregables; con la franja que mueve los
  saltos y los tres tamaños de firma; y el control, que sin la regla y con la franja detecta apartados
  partidos. Se verifica con `./tests.sh` en verde.
- [x] 2.3 Con E3-H2.T1 y E3-H1.T5 traídos con un merge, añadir el test del contrato completo que pide
  ADR-0023 (RNF-4, C-CON-3): de 1 a 10 entregables con notas de 140 caracteres, toda la documentación y
  nombres largos de cliente y de proyecto, con todas las comprobaciones de maquetación, la del presupuesto
  incluida. Tests en `tests/ui/test_contract_generation.py` (RF-30, RF-33): CA-1 sin configurar nada y
  CA-2 con un directorio propio, generando desde la página. Se verifica con `./tests.sh` en verde.
- [x] 2.4 Tratar como problema de firma la que tiene más de 178.956.970 píxeles (decisiones 1 a 3): hallazgo
  R-1 de la revisión adversarial del ticket. Tests en `tests/integration/test_png.py` (RF-30): el máximo se
  admite y con un píxel más no, y el número es el doble de `PIL.Image.MAX_IMAGE_PIXELS`. Tests en
  `tests/domain`, `test_configuration.py`, `test_startup.py`, `test_open_jobs.py` y
  `tests/ui/test_contract_generation.py` (RF-30, RF-33): los dos scenarios nuevos, con el texto exacto y sin
  que se escriba ningún PDF. Poner al día `README.md`, con la aprobación del usuario. Se verifica con
  `./tests.sh` en verde.
- [x] 2.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-CON-1, C-CON-2, C-CON-3, y la condición propia (2.3).
  A mano, con `./start.sh` y Chrome, abriendo los PDF: CA-1, CA-2, los tres tamaños de CA-6 y CA-7 con 1, 5
  y 10 entregables, al lado del contrato 20240024.
  - A la vista (24/12/2026), con `./start.sh` sobre directorios temporales: el contrato generado desde la
    página con Chromium automatizado con Playwright, no a mano con Chrome, a 1366 × 768, y los PDF
    abiertos como imágenes con `pdftoppm`. CA-1; CA-2 con los tres tamaños de CA-6, cada uno con una firma
    dibujada con un marco, que se ve entero; y CA-7 con 1, 5 y 10 entregables y notas de 140 caracteres.
    En los siete, «Conformidad» está entera en la última página, la firma va encima del nombre del
    diseñador sin deformarse y el hueco del cliente queda vacío. Al lado del contrato 20240024, el
    apartado es igual salvo el hueco para firmar, de 2,5 cm (decisión 5), más bajo que el del original.
  - `./tests.sh`, 1270 tests y prueba de humo en verde; `./tests-browser.sh`, 23 en verde.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2 y C-CON-1 a C-CON-3 cumplen. P-1 se mira en la integración
    continua tras el push; P-3, con la revisión adversarial del ticket.
  - Tras la revisión adversarial (`reports/2026-12-24-adversarial-review-E3-H3.T2.md`), a la vista con
    `./start.sh` y una firma de 20000 × 10000: aviso al arrancar y en la página, el encargo sigue en
    preparación y no aparece ningún PDF. `./tests.sh`, 1283 tests y prueba de humo en verde;
    `./tests-browser.sh`, 23 en verde.

## 3. E3-H3.T3 · Medir el contrato completo y recorrer la épica

- [x] 3.1 Añadir `tests/ui/test_e3_journey.py`, que recorre el «Terminada cuando» de E3 (N-FUN-3; RF-22 a
  RF-26, RF-28 a RF-30, RF-33, RF-34, RF-36, RF-40): desde la pantalla de inicio, un encargo al que le falta
  algo no se genera y se dice qué falta; completo, queda «<número> - <cliente>.pdf» en el directorio de
  salida, con sus datos, entregables, documentación, presupuesto, fecha, validez y la firma de ejemplo; el
  encargo leído con un repositorio nuevo queda con «PDF generado», su fecha y su fichero. Se verifica con
  `./tests.sh` en verde.
- [x] 3.2 Medir y anotar en `docs/prd/mediciones-rnf.md`, con la aprobación del usuario (N-VER-1): RNF-5, el
  tiempo de CA-8 con la herramienta arrancada con `./start.sh`, desde el clic hasta que el PDF está en el
  directorio de salida; RNF-4, la revisión visual de los contratos de 1 a 10 entregables con notas de 140
  caracteres; y RNF-10, la de los textos y formatos del PDF. Se verifica con las tres filas, cada una con su
  fecha, sus condiciones, el commit y el resultado frente al umbral. Un resultado que no cumple abre un Bug
  y no se corrige aquí (N-VER-2).
- [x] 3.3 Verificar DoD P-1 a P-6, N-VER-1, N-VER-2, N-VER-3, C-CON-1, C-CON-2, C-CON-3, y las condiciones
  propias: N-FUN-3 (3.1) y las mediciones (3.2). A mano, la historia entera de punta a punta con
  `./start.sh`.
  - A la vista (24/12/2026), con `./start.sh` sobre directorios temporales: la historia de punta a punta
    con Chrome sin ventana, automatizado con Playwright, no a mano, a 1366 × 768. Con la configuración de
    ejemplo, con una propia sin `firma.png` y con una propia con una firma de 500 × 100: sin documentación
    no se genera y se dice; sin firma, el aviso de la firma, junto al de la documentación y después solo, y
    ningún PDF; con firma, el PDF lleva la propia (500 × 100) o la de ejemplo (360 × 120). Sin
    desplazamiento horizontal.
  - `./tests.sh`, 1287 tests y prueba de humo en verde.
  - DoD: P-2, P-4 a P-6, N-VER-1 a N-VER-3, C-CON-1 a C-CON-3, N-FUN-3 (`tests/ui/test_e3_journey.py`) y
    las mediciones cumplen. Las tres mediciones están en `docs/prd/mediciones-rnf.md` y cumplen su umbral,
    así que no se abre ningún Bug. P-1 se mira en la integración continua tras el push; P-3, con la
    revisión adversarial del ticket.

## Workflow follow-up

- Tras cada grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- `/openspec-archive-change` después de archivar `e3-h1-generate-contract`, que crea la capability
  `contracts`, y `e3-h2-price-breakdown`. El pull request de la historia se fusiona el último de los tres.
