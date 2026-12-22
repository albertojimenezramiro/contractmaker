# ADR-0023 · El contrato en PDF, con una plantilla Jinja2 y WeasyPrint

**Fecha:** 22/12/2026 · **Estado:** Aceptado · **Decisión:** D-11 · **Nivel:** Acotada

## Contexto

E3 genera el contrato en PDF, que es el final del recorrido. Hay que decidir cómo se
compone el texto de la plantilla con los datos del encargo, con qué se convierte en PDF y
en qué orden se escriben el fichero y el bloqueo del encargo (H-4). El contrato es casi
todo texto fijo, de unas 8 páginas, con dos listas, una tabla y la imagen de la firma.

Factores que pesan, por prioridad: F-1 — una persona, con plazo; F-2 — que se pueda
mantener; F-16 — responsabilidades separadas; F-4 — Docker en local, en marcha en 15
minutos o menos; F-5 — que se pueda probar bien; F-7 — el PDF queda en un directorio del
equipo; F-9 — sin partir el presupuesto ni dejar títulos sueltos; F-11 — 10 segundos o
menos para generar el PDF.
Decisiones previas que limitan: ADR-0001 — sin servicios externos; ADR-0003 — el dominio
no depende de cómo se genera el PDF; ADR-0004 — Python 3.14; ADR-0016 — el bloqueo está en
el dominio y los importes los calcula el dominio; ADR-0021 — la imagen de producción no
lleva navegador.
Condiciones que debe respetar: ninguna; D-11 es la última decisión pendiente del mapa.

## Opciones consideradas

### A. Jinja2 3.1.6 + WeasyPrint 70.0

Jinja2 rellena una plantilla HTML y WeasyPrint la convierte en PDF con las reglas de CSS
para páginas, sin navegador.

- **A favor:** F-1 y F-2, HTML y CSS son estándares, y Jinja2 ya está en la imagen, porque
  lo instala NiceGUI; F-5, el texto del contrato se comprueba sobre el HTML, sin abrir el
  PDF, y la API pública dice en qué página cae cada elemento; F-9, ningún defecto en la
  prueba; F-11, 0,22 s.
- **En contra:** F-4, necesita librerías del sistema (Pango y HarfBuzz) y la imagen pasa de
  221 a 315 MB; es la más lenta de las tres, lejos del límite.

### B. Typst 0.15.1, con el paquete de Python `typst` 0.15.2

Un lenguaje propio para maquetar documentos, con su compilador.

- **A favor:** F-9, los títulos van por defecto con lo que les sigue; F-4, sin librerías
  del sistema, salvo las fuentes; F-11, 0,02 s.
- **En contra:** F-1, un lenguaje nuevo que solo serviría para esto; F-2, sigue en
  versiones 0.x y el paquete de Python lo mantiene un tercero; F-5, el texto final solo se
  comprueba compilando; F-4, la imagen queda casi igual que con A (311 MB).

### C. Jinja2 + Chromium, con Playwright 1.66.1

La misma plantilla HTML, impresa a PDF por un navegador sin ventana.

- **A favor:** F-1, Playwright ya se usa en los tests; F-11, 0,11 s.
- **En contra:** F-4, mete un navegador entero en la imagen del diseñador, lo que ADR-0021
  evitó; F-5, no se encontró una forma de saber en qué página cae cada elemento sin
  analizar el PDF.

ReportLab 5.2.0 se descartó sin evaluarlo a fondo: el documento se compone con código
Python, pieza a pieza, y el contrato es casi todo texto fijo.

## Decisión

A: una plantilla HTML con Jinja2, convertida a PDF con WeasyPrint. El motivo principal son
F-1 y F-2, con F-5: tecnologías estándar, sin un lenguaje nuevo, y un contrato cuyo texto
se prueba sin abrir el PDF. Las tres opciones pueden cumplir F-11, y A y B cumplieron F-9
en la prueba.

Typst sería la opción correcta si el contrato creciera en maquetación compleja o si las
librerías del sistema dieran problemas al construir la imagen. Chromium es la salida más
barata si WeasyPrint falla, porque conserva casi toda la plantilla.

Cómo se aplica:

- **Capas (ADR-0003):** el dominio da los datos del contrato ya calculados. Un módulo
  aparte, detrás de un `Protocol`, los convierte en PDF, y es el único que importa Jinja2 y
  WeasyPrint.
- **Plantilla:** el texto fijo va en la plantilla, dentro del código, y no se edita desde
  la herramienta (RF-34). Los datos se escapan siempre al entrar en el HTML. Un dato que
  falta hace fallar la generación en vez de dejar un hueco (RF-24).
- **Orden de las escrituras (H-4):**
  1. componer el PDF entero en memoria;
  2. escribirlo en un fichero temporal del directorio de salida;
  3. sustituir el definitivo de forma atómica;
  4. borrar el PDF anterior del encargo si tenía otro nombre (RF-23);
  5. guardar en la base de datos, en una transacción, el bloqueo, la fecha y el nombre del
     fichero.

  La base de datos va la última: es la que confirma que el contrato se ha generado. Si se
  interrumpe antes, el encargo sigue en preparación, que es un estado válido aunque el PDF
  nuevo ya esté en el directorio, y se arregla generándolo otra vez. Si falla un paso, el
  encargo no se bloquea. El nombre del fichero se guarda porque el cliente puede cambiar
  después, y sin él no se sabría qué PDF borrar.
- **Comprobación de la maquetación (H-7):** los tests comprueban, con la API pública
  (`Page.anchors`), que el presupuesto empieza y acaba en la misma página y que cada título
  va con lo que le sigue. La medida de RNF-4 sigue siendo la revisión visual.
- **Prueba con el contrato real (H-7):** el primer ticket que genere el contrato completo la
  repite con el texto real de la plantilla, de 1 a 10 entregables con notas de 140
  caracteres, toda la documentación y nombres largos de cliente y de proyecto. Los
  encargos urgentes se prueban en E4, que es donde se pueden crear.
- **Versiones y fuentes:** WeasyPrint va con versión exacta, y la imagen lleva las fuentes
  Liberation, las del contrato actual, para que el PDF salga igual en todos los equipos.

## Consecuencias

- **Buenas:**
  - el texto y el aspecto del contrato se cambian en una plantilla HTML y su CSS;
  - un encargo con «PDF generado» tiene siempre su PDF, completo, en el directorio de
    salida, mientras no se borre desde fuera;
  - la comprobación automática no depende de una API interna, como en la prueba de
    concepto de D-4.
- **Malas:**
  - la imagen de producción crece unos 94 MB y depende de librerías de Debian, cuya versión
    no fija el repositorio;
  - WeasyPrint no es un navegador: el CSS que se vea bien en uno puede salir distinto en el
    PDF;
  - si se interrumpe entre los pasos 3 y 5, queda en el directorio de salida un PDF de un
    encargo que sigue en preparación, y el anterior ya no está;
  - si, tras esa interrupción, se cambia el cliente antes de volver a generar, ese PDF queda
    sin borrar, porque su nombre no llegó a guardarse.
- **Sobre las decisiones aplazadas:** ninguna queda pendiente en el mapa.

## Qué haría cambiar la decisión

Que, con el contrato real y dentro de las condiciones de RNF-4, quede un defecto de
maquetación que no se pueda evitar con CSS; o que generar el PDF tarde más de 10 segundos
(RNF-5).

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| WeasyPrint 70.0 (08/09/2026), Python 3.10 o superior, licencia BSD de 3 cláusulas | https://pypi.org/project/weasyprint/, https://github.com/Kozea/WeasyPrint | 22/12/2026 |
| WeasyPrint admite `break-before`, `break-after` y `break-inside` en páginas, `orphans` y `widows`, y `@page` con pies | https://doc.courtbouillon.org/weasyprint/stable/api_reference.html | 22/12/2026 |
| `Page.anchors` es API pública y da los elementos con ancla de cada página | https://doc.courtbouillon.org/weasyprint/stable/api_reference.html | 22/12/2026 |
| Librerías del sistema que necesita en Debian | https://doc.courtbouillon.org/weasyprint/stable/first_steps.html | 22/12/2026 |
| Jinja2 3.1.6 (05/03/2025), ya instalado en la imagen de producción | https://pypi.org/project/Jinja2/, imagen `contractmaker:latest` | 22/12/2026 |
| Typst 0.15.1 (17/07/2026), licencia Apache 2.0; paquete `typst` 0.15.2 (05/11/2026), con versión para Python 3.14 | https://github.com/typst/typst/releases, https://pypi.org/project/typst/ | 22/12/2026 |
| Typst: `breakable` evita partir un bloque; `sticky` lo une al siguiente y viene activado en los títulos | https://typst.app/docs/reference/layout/block/ | 22/12/2026 |
| Playwright 1.66.1 (18/12/2026); `page.pdf()` genera el PDF con el CSS de impresión | https://pypi.org/project/playwright/, https://playwright.dev/python/docs/api/class-page | 22/12/2026 |
| ReportLab 5.2.0 (22/12/2026) | https://pypi.org/project/reportlab/ | 22/12/2026 |
| 120 documentos de relleno (1 a 10 entregables con notas de unos 140 caracteres, 12 posiciones distintas del presupuesto): con reglas de salto, ninguna tabla partida ni título del presupuesto separado, con WeasyPrint y con Typst; sin ellas, la comprobación detecta 34 tablas partidas y 4 títulos separados con WeasyPrint, y 39 y 4 con Typst | prueba desechable, sin conservar | 22/12/2026 |
| Tiempo de un PDF de relleno con 10 entregables (documentos parecidos, no idénticos): WeasyPrint 0,22 s, Typst 0,02 s, Chromium 0,11 s | prueba desechable, sin conservar | 22/12/2026 |
| Imagen de producción de 221 MB; con WeasyPrint y las fuentes, 315 MB; con Typst y las fuentes, 311 MB | prueba desechable, sin conservar | 22/12/2026 |
| Con texto de relleno y firma de ejemplo, 20 variantes sin defectos en la revisión visual, de 0,3 a 0,6 s | prueba de concepto de D-4, rama `poc/d4-nicegui` | 27/11/2026 |

- **No comprobado:** el texto real del contrato, los encargos urgentes, toda la
  documentación y los nombres largos; los títulos de las cláusulas (solo se probó el del
  presupuesto); el tamaño de la imagen de producción con Chromium y su control de los
  saltos de página; la secuencia de escrituras ante un cierre a mitad.
