# Tasks

Cada tarea es un commit (Conventional Commits en inglés, ámbito `I1-T1`) que deja
`tests.sh` en verde, y desde la 1.2 también `tests-browser.sh`. Los tests se escriben
antes que el código y se ve que fallan; los de navegador son los de la prueba de concepto
(rama `poc/e2e-playwright`, carpeta `poc/e2e/`), que se llevan a `tests/browser` con el
código en inglés, con tipos y con Ruff.

## 1. I1-T1 · Capa de tests con navegador real

- [x] 1.1 Añadir `requirements-browser.txt` (`-r requirements-test.txt` y
  `playwright==1.66.1`) y la etapa `browser` del `Dockerfile`, entre `test` y
  `production`, con `libatomic1`, las dependencias y el Chromium de Playwright en
  `/ms-playwright`. Se verifica con: `docker build --target browser` termina, dentro de
  la imagen Chromium arranca y abre una página, `docker build .` sigue construyendo la
  etapa de producción y `./tests.sh` pasa igual que antes (D2).
- [x] 1.2 Añadir `tests-browser.sh`, `--ignore=tests/browser` en el `addopts` de
  `pyproject.toml`, `tests/browser/conftest.py` y `tests/browser/serve.py` con sus
  fixtures (aplicación real en su propio proceso, puerto libre y datos temporales,
  ventana de 1366 × 768, idioma a elegir, y fallo del test si la consola registra un
  error), y el test del doble clic en «Quitar» (RF-9, AR-1 de E1-H4.T5). Se verifica con:
  `./tests-browser.sh` pasa con 1 test; `./tests.sh` pasa con los mismos 520 tests y el
  100 % de cobertura sin ejecutarlo, también con `./tests.sh tests`; y un `tests-browser.sh`
  con un test roto termina con un código distinto de 0 (D1, D4).
- [x] 1.3 Añadir el test de que la lista y la página más larga de un encargo no tienen
  desplazamiento horizontal a 1366 × 768 (RNF-9, C-UI-3). Se verifica con:
  `./tests-browser.sh` pasa con 2 tests.
- [x] 1.4 Añadir el test de que, con el navegador en inglés, `05/02/2027` se guarda como el
  5 de febrero de 2027 (RNF-10). Se verifica con: `./tests-browser.sh` pasa con 3 tests.
- [x] 1.5 Añadir el test de que una casilla de documentación se marca y se desmarca con la
  barra espaciadora y conserva el foco (RF-12). Se verifica con: `./tests-browser.sh` pasa
  con 4 tests.
- [x] 1.6 Añadir a `tests.sh` el paso que comprueba que la imagen de producción no lleva
  Playwright y falla si lo lleva o si el comando no pudo ejecutarse (D3). Se verifica con:
  `./tests.sh` pasa y muestra el mensaje del paso nuevo; con `pip install playwright`
  añadido a la etapa `base` a modo de prueba, `./tests.sh` termina con un código distinto
  de 0 y dice que la imagen de producción lleva Playwright (se deshace sin commit).
- [x] 1.7 Añadir a `.github/workflows/ci.yml` el trabajo `browser`, independiente de
  `checks`, con `timeout-minutes: 15`, que ejecuta `./tests-browser.sh` (D5). Se verifica
  con: el YAML se carga, tiene los dos trabajos y ninguno lleva `needs`; el resultado real
  se ve en GitHub tras el push.
- [x] 1.8 Documentar cómo se ejecutan estos tests en la §1.4 del `README.md` (requisito y
  comando) y en «Comandos» de `CLAUDE.md` (C-ENT-3). Se verifica con: el comando
  documentado, ejecutado tal cual desde un clon limpio de la rama, hace lo que dice.
- [x] 1.14 Añadir a `tests/browser` el test de la fixture de la consola: con `pytester`
  (`runpytest_subprocess`) ejecuta un test mínimo que escribe `console.error('boom')` en una
  página y comprueba que termina con un error al cerrarse y que la salida lleva `boom`
  (ADR-0021, D6). Se verifica con: `./tests-browser.sh` pasa con 5 tests; sin el
  `assert errors == []` de la fixture, el test nuevo falla (se deshace sin commit).
- [x] 1.15 Hacer que `tests.sh` compruebe también que la imagen de producción no tiene
  `/ms-playwright`, con el patrón `test ! -e` de ADR-0017 y fallando también si el comando no
  pudo ejecutarse (D3). Se verifica con: `./tests.sh` pasa y muestra el mensaje del paso
  nuevo; con `RUN mkdir /ms-playwright` añadido a la etapa `base` a modo de prueba,
  `./tests.sh` termina con un código distinto de 0 y lo dice (se deshace sin commit).
- [x] 1.16 Reflejar en el ticket I1-T1 el test nuevo (5 tests en vez de 4) y la comprobación
  de `/ms-playwright`, y anotar que los mutantes, el tiempo y la definición de terminado de
  las tareas 1.9, 1.11 y 1.12 se hicieron antes de ellos. Se verifica con: el ticket habla
  de 5 tests y cita ambas comprobaciones.
- [x] 1.9 Comprobar con mutantes que los tests fallan por el motivo que dicen, sin dejar
  commit: quitar el filtro del segundo clic de «Quitar» (falla el del doble clic); una
  etiqueta ancha en la página del encargo (falla el del desplazamiento); intercambiar día y
  mes en `parse_date` (falla el del idioma); un mutante que haga perder el foco a la
  casilla de documentación, por ejemplo recrear la lista al marcarla (falla el del
  teclado; si no hay forma natural de hacerlo, se anota que ese test no tiene mutante, sin
  disimularlo); y un `console.error` añadido a una página (falla el test que la visita y
  dice el error). Se verifica con: cada mutante hace fallar el test indicado y, al
  deshacerlo, `./tests-browser.sh` vuelve a pasar.
- [x] 1.10 Comparar una vez la etapa propia con la imagen oficial de Playwright (tamaño,
  tiempo de construcción y versión de Python) y anotar el resultado y la decisión en las
  notas del ticket. Se verifica con: la nota tiene las tres cifras de cada opción; si la
  oficial es claramente mejor, se cambia el `FROM` en un commit aparte y `./tests-browser.sh`
  vuelve a pasar (D2).
- [x] 1.11 Ejecutar `./tests-browser.sh` 5 veces seguidas y anotar el tiempo de
  construcción desde cero, el de ejecución y el peso de la imagen. Se verifica con: las
  5 ejecuciones pasan y la nota tiene las cifras; si alguna falla sin motivo, no se
  sigue: se averigua antes.
- [x] 1.12 Verificar la definición de terminado del ticket: P-1 a P-6, N-HAB-1, N-HAB-2,
  C-ENT-1, C-ENT-2 y C-ENT-3. Se verifica con: cada condición tiene su evidencia en las
  notas del ticket; P-1 queda pendiente del primer push. No produce commit si no cambia
  ficheros.
- [x] 1.13 Cerrar el ticket I1-T1 y su habilitador: marcar en el ticket cada criterio de
  «Terminado cuando» con su evidencia, escribir su tabla «Verificación manual» y el
  resultado de 1.9 a 1.11, y poner el estado «implementado» (pasa a «hecho» tras ver la
  integración continua, como dice el seguimiento al final). Se verifica con: cada criterio tiene una tarea hecha que lo cubre y
  `./tests.sh` sigue en verde.

## Workflow follow-up

- Verificar el cambio con `/openspec-verify-change`.
- Revisarlo con `/adversarial-review`; con un veredicto FAIL no se archiva.
- Tras el push de la rama, anotar en las notas del ticket cuánto tardan los dos trabajos
  en GitHub Actions y que `browser` pasa (condición del ticket y de ADR-0011: menos de
  10 minutos), pasar el ticket a «hecho» y subir ese commit.
- Archivar el cambio en esta misma rama con `/openspec-archive-change`, antes de abrir el
  pull request. Después de archivar, la línea «Cambio de OpenSpec» del ticket apunta a la
  ruta del cambio archivado (`openspec/changes/archive/<fecha>-i1-t1-browser-tests`).
- El usuario fusiona el pull request con *merge commit* cuando pasen `checks` y `browser`,
  y decide a mano si `browser` pasa a exigirse en las reglas de la rama `main`.
