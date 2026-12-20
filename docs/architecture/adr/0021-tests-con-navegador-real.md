# ADR-0021 · Una capa pequeña de tests con navegador real, con Playwright

**Fecha:** 21/12/2026 · **Estado:** Aceptado ·
**Decisión:** D-17 (nueva, a añadir al mapa) · **Nivel:** Transversal
· **Modifica:** ADR-0010 (su opción B, que descartó), ADR-0011 (un segundo script y un segundo trabajo en la integración continua)

## Contexto

ADR-0010 decidió tres niveles de tests sin navegador y dejó en manual lo que solo se ve en
uno: el aspecto con el idioma del navegador, el desplazamiento horizontal de RNF-9 y los
errores de JavaScript. Dijo qué haría cambiar la decisión: que una medición manual
encuentre un defecto que ningún test automático detectó; entonces se añade la capa B, solo
para ese caso.

Desde entonces ha pasado lo siguiente:

- **Un defecto que `User` no podía ver.** En E1-H4.T5, la revisión adversarial encontró
  AR-1 (Major): un doble clic en «Quitar» quitaba también el entregable siguiente, sin
  aviso, porque la fila de abajo sube bajo el puntero. Se reprodujo en Chrome con clics
  separados 60, 120 y 200 ms; el fixture `User` envía los eventos al instante. El test
  que lo cubre hoy comprueba que el botón tiene el filtro (`event.detail`), no lo que
  hace en el navegador.
- **Una pasada manual en cada historia, que no se conserva.** Los diseños de E1-H3 y
  E1-H4 dicen que las pruebas con Chrome sin interfaz «no se conservan», y las notas de
  E1-H2 a E1-H5 las repiten a 1366 × 768 (N-FUN-2, C-UI-3, C-UI-6). Cada historia
  vuelve a escribir sus scripts.
- **Una prueba de concepto** (rama `poc/e2e-playwright`, 21/12/2026) con cuatro tests de
  navegador real contra la aplicación real. Su README tiene las mediciones.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-5 — se evalúan el código y los tests; F-13 — 1366 × 768, castellano con formatos
españoles; F-2 — semilla de un producto real; F-10 — no perder nada confirmado.
Decisiones previas que limitan: ADR-0010 — tres niveles sin navegador; ADR-0011 — la
integración continua ejecuta `./tests.sh`; ADR-0020 — cada regla se prueba donde se
observa, y los casos de límite en `tests/domain`; ADR-0017 — la imagen de producción no
lleva herramientas de desarrollo.
Condiciones que debe respetar: D-12 — que los tests corran sin intervención y en el
contenedor; F-4 — la imagen del diseñador no cambia.

## Opciones consideradas

### A. Seguir como está: sin navegador en los tests, con la pasada manual en cada historia

- **A favor:** F-1, nada que añadir ni mantener; la imagen de test sigue en 253 MB.
- **En contra:** F-5 y F-13, lo que solo se ve en un navegador se vuelve a comprobar a
  mano cada vez y nada impide que vuelva a romperse; AR-1 solo salió porque la revisión
  adversarial lo probó en Chrome.

### B. Una capa pequeña con Playwright, en un script y un trabajo de la integración continua aparte

Un cuarto nivel, `tests/browser`, solo para lo que `User` no puede observar. La
aplicación real arranca en su propio proceso, con un directorio de datos temporal, y un
Chromium con la ventana de 1366 × 768 y el idioma del navegador a elegir la recorre.

- **A favor:** F-5 y F-13, las comprobaciones que hoy se hacen a mano se conservan y se
  repiten solas; el test comprueba el efecto y no el mecanismo, así que vale para
  cualquier corrección buena de AR-1; en la prueba de concepto, 4 tests en unos 10 s y 20
  de 20 ejecuciones en verde.
- **En contra:** F-1, una dependencia externa más (C-ENT-2) y una imagen de 1,53 GB frente
  a 253 MB; otro script y otro trabajo en la integración continua; la capa puede crecer
  hasta duplicar los tests de interfaz.

### C. La misma capa con `Screen`, el fixture de NiceGUI (Selenium)

- **A favor:** F-1, es el camino que documenta NiceGUI, sin una dependencia que no
  mencione.
- **En contra:** su documentación dice que solo se ha probado con el controlador de
  Chrome y que se use «solo si es absolutamente necesario»; la prueba de concepto no la
  evaluó; Playwright da, sin Selenium, el idioma, el tamaño de ventana y el clic con
  `click_count` como opciones, y esperas automáticas.

Una variante de B, meter los tests en `./tests.sh`, hace pagar 1,53 GB y la espera a cada
ejecución local de las comprobaciones que no necesitan navegador. Se descarta (ver
Decisión).

## Decisión

B: una capa pequeña de tests con Playwright, en un script y un trabajo de la integración
continua aparte. El motivo principal es F-5 y F-13 sin pagar F-1: se conserva lo que hoy
se rehace a mano en cada historia, y el coste (la imagen y el segundo trabajo) queda
fuera de `./tests.sh`, que sigue siendo rápido.

**Qué entra.** Solo lo que `User` no puede observar:

- eventos reales del navegador: clics repetidos con retardo, foco, teclado;
- la maquetación a 1366 × 768 sin desplazamiento horizontal (RNF-9);
- el idioma del navegador: números y fechas escritos a la española con el navegador en
  inglés (RNF-10);
- los errores de la consola del navegador, que hacen fallar cualquier test de la capa.

**Qué no entra.** Las reglas de negocio y sus límites (ADR-0020), los cálculos, lo que
`User` ya prueba bien, el aspecto del PDF (RNF-4 sigue siendo revisión visual) ni las
mediciones con una persona (RNF-1, RNF-2, RNF-5).

**Cuándo se añade un test.** Cuando una verificación o una revisión encuentra en el
navegador un fallo que `User` no puede ver (como AR-1), el ticket que lo corrige lo
añade (N-BUG-1); y cuando un criterio de interfaz que hoy es `[manual]` se puede
comprobar con un navegador.

**Tope.** 12 tests, hasta que se revise esta decisión. Cada test cita el RF, RNF o ADR que
prueba (P-2) y, si nace de un hallazgo, su id.

**Cómo corre.**

- `tests/browser` con `pytest` y la API síncrona de Playwright, sin el plugin de pytest.
- Una etapa `browser` en el `Dockerfile`, sobre la de test, con `libatomic1`,
  Playwright con versión exacta (C-ENT-2) y su Chromium. La imagen de producción no
  cambia y una comprobación como la de ADR-0017 vigila que no lleve Playwright.
- Un script `tests-browser.sh`, igual en el equipo y en la integración continua, y un
  segundo trabajo en `ci.yml` que lo ejecuta. `./tests.sh` no lo ejecuta.
- La aplicación se arranca en su propio proceso, con un directorio de datos temporal y sin
  la variable `PYTEST_CURRENT_TEST`, que NiceGUI toma por un test de pantalla propio.

**Qué cambia en el resto.** Con este ADR:

- ADR-0010: su estado pasa a «Aceptado; modificado por ADR-0021 (la opción B)». ADR-0011:
  igual, por el segundo script.
- `docs/architecture/decisions.md`: D-10 y D-12, «modificada por ADR-0021»; y la fila D-17.
- Definición de terminado: C-ENT-1 pasa a «la CI ejecuta `./tests.sh` y
  `./tests-browser.sh`»; N-FUN-2 y C-UI-3 dejan en manual solo lo que tenga test de
  navegador.

Con el ticket que lo implementa, que añade `tests-browser.sh`, la etapa del `Dockerfile`
y el trabajo de `ci.yml`: la §1.4 del `README.md` y «Comandos» de `CLAUDE.md` (C-ENT-3).

**Puntos abiertos del borrador, decididos al aceptarlo (21/12/2026), tal como estaban:**
el tope es de 12 tests; la capa va en un segundo script y un segundo trabajo de la
integración continua, lo que cambia C-ENT-1; la carpeta se llama `tests/browser`; y la
capa se revisa si, en las historias de E1 a E2, dos tests de navegador fallan sin un fallo
real.

A sería la opción correcta si en las próximas historias no apareciera ningún fallo que
solo vea un navegador y la pasada manual bastara. C, si NiceGUI recomendara otra
herramienta o Playwright dejara de funcionar con su versión.

## Consecuencias

- **Buenas:**
  - lo que hoy se comprueba a mano en cada historia se conserva y se repite en cada
    cambio;
  - un fallo como AR-1 salta con un mensaje claro y sin depender de cómo se corrija;
  - `./tests.sh` sigue igual de rápido y la imagen del diseñador no cambia.
- **Malas:**
  - una dependencia externa más, con una imagen de test de 1,53 GB y otra etapa del
    `Dockerfile` que mantener;
  - otro script y otro trabajo en la integración continua, y una regla de la definición
    de terminado que cambia (C-ENT-1);
  - la capa puede crecer y empezar a duplicar los tests de interfaz; el tope y el criterio
    de entrada la frenan, pero nada automático los comprueba;
  - el navegador es el Chromium de Playwright, no el Google Chrome con el que se han hecho
    las comprobaciones manuales;
  - 20 ejecuciones no prueban que no haya tests inestables a largo plazo.
- **Sobre las decisiones aplazadas:**
  - D-11: queda abierta; el aspecto del PDF no entra en esta capa.
  - D-9: no le afecta.

## Qué haría cambiar la decisión

Que, en las historias de E1 a E2, dos tests de navegador fallen sin un fallo real: se
revisa la capa o se pasa a A. Que no aparezca ningún fallo de navegador que `User` no
viera: A. Que el trabajo de la integración continua supere los 10 minutos (el umbral de
ADR-0011): se cachean las capas de la imagen o se ejecuta solo en las ramas de historia.
Que NiceGUI documente otra herramienta de navegador para sus tests: se compara con ella.
Que el repositorio pase a privado y se agote la cuota de la integración continua.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| `Screen` usa Selenium y solo se ha probado con el controlador de Chrome; se recomienda «solo si es absolutamente necesario» | https://nicegui.io/documentation/screen | 21/12/2026 |
| La documentación de NiceGUI sobre tests no menciona Playwright | https://nicegui.io/documentation/section_testing, /screen y /user | 21/12/2026 |
| `User` sustituye el navegador por una simulación ligera: el JavaScript se simula, no hay desplazamiento y no hay comportamiento propio del navegador | https://nicegui.io/documentation/user | 21/12/2026 |
| `Mouse.down`, `Mouse.up` y `Mouse.click` aceptan `click_count` (`UIEvent.detail`); `Mouse.dblclick` no | https://playwright.dev/python/docs/api/class-mouse | 21/12/2026 |
| `Browser.new_context` acepta `locale` (cambia `navigator.language` y `Accept-Language`) y `viewport` | https://playwright.dev/python/docs/api/class-browser | 21/12/2026 |
| Playwright espera de forma automática a que el elemento sea visible, estable, reciba eventos y esté habilitado antes de actuar | https://playwright.dev/python/docs/actionability | 21/12/2026 |
| Desde la 1.65, en Linux, las imágenes mínimas como `python:*-slim` pueden no traer `libatomic.so.1`, que se instala con `libatomic1` | https://playwright.dev/python/docs/intro | 21/12/2026 |
| La imagen oficial recomendada es `mcr.microsoft.com/playwright/python:v1.66.0-noble`, con los navegadores y sus dependencias; el paquete de Python no viene incluido; se recomienda `--ipc=host` | https://playwright.dev/python/docs/docker | 21/12/2026 |
| Playwright pide Python 3.8 o superior, sin tope | https://playwright.dev/python/docs/intro | 21/12/2026 |
| Con Playwright 1.66.1 y Python 3.14 se construyó la imagen (1,53 GB, 2 min 20 s la primera vez) y 4 tests pasaron en 20 de 20 ejecuciones, a 10 s la suite sola y a 13-14 s con 4 a la vez, sin `--ipc=host` | prueba de concepto, rama `poc/e2e-playwright` | 21/12/2026 |
| El test del doble clic falla sin la corrección de AR-1 (quedan 4 entregables y no 5); el del desplazamiento falla con una línea ancha; el del navegador en inglés falla con día y mes intercambiados | prueba de concepto, rama `poc/e2e-playwright` | 21/12/2026 |

- **No comprobado:**
  - el tamaño de la imagen oficial de Playwright, ni que traiga Python 3.14, que se
    compararía con construir la propia como en la prueba de concepto;
  - el tiempo del trabajo en GitHub Actions;
  - que el test del teclado detecte un fallo (no tiene mutante);
  - Firefox y WebKit;
  - que el Chromium de Playwright y el Google Chrome del diseñador se comporten igual;
  - si NiceGUI recomienda algo para probar con Playwright (su documentación no lo menciona).
