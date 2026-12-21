# Design

## Context

ADR-0021 (aceptado) ya decide lo grande: una capa pequeña de tests con Playwright, en un
segundo script y un segundo trabajo de la integración continua, con el tope de 12 tests y
la carpeta `tests/browser`. La rama `poc/e2e-playwright` (`poc/e2e/`) ya demostró que
funciona: 4 tests, 20 ejecuciones seguidas en verde, unos 10 s cada una y una imagen de
1,53 GB frente a los 253 MB de la de test. Este cambio la lleva al repositorio sin tocar
`contractmaker/` ni la imagen de producción. Mantiene el motivo en
[proposal.md](proposal.md).

Dos hechos del repositorio condicionan el diseño:

- `pyproject.toml` fija `testpaths = ["tests"]`, así que `./tests.sh` recogería
  `tests/browser` y fallaría en la importación de Playwright, que su imagen no tiene.
- El `Dockerfile` termina con la etapa de producción, para que un `docker build` sin
  `--target` construya esa. La etapa nueva no puede ir detrás.

## Goals / Non-Goals

**Goals:**

- Que `./tests.sh` siga igual: mismos pasos, 520 tests, cobertura del 100 %, sin ejecutar
  nada de `tests/browser` y sin Playwright en su imagen.
- Que `tests/browser` pase por el lint, el formato y el test de citas de `./tests.sh`
  (P-2) aunque ese script no lo ejecute.
- Que ejecutar la capa sea un comando: `./tests-browser.sh`, igual en el equipo y en la
  integración continua.

**Non-Goals:**

- Ningún test de navegador más que los 4 de la prueba de concepto y el que prueba la
  fixture de la consola (D6). Los de E2 en adelante los trae cada historia, con el tope de
  ADR-0021.
- Tocar `contractmaker/`, `start.sh` o la imagen de producción.
- Cachear las capas de la imagen entre ejecuciones de la integración continua: primero se
  mide cuánto tarda sin caché.
- Probar con Firefox o WebKit, o con Chrome en vez de Chromium (ADR-0021 lo deja fuera).

## Decisions

Cada decisión se ha comprobado con los niveles de `/arch-decisions:map-decisions`
(reversibilidad y número de historias que dependen de ella). Ninguna contradice ni amplía
ADR-0021, ADR-0010 ni ADR-0011, ninguna resuelve una decisión del mapa y ninguna fija una
regla para historias futuras más allá de la que ya fija ADR-0021: todas son **locales**, y
por eso se quedan aquí y no piden un ADR.

### D1. `tests/browser` queda fuera de `./tests.sh` con `--ignore` en `addopts`

`addopts` de `pyproject.toml` añade `--ignore=tests/browser`. `tests-browser.sh` ejecuta
`pytest tests/browser -o addopts="" --import-mode=importlib -p no:cacheprovider -W ignore::pytest.PytestConfigWarning`:
sin el `addopts` del proyecto no hay cobertura de `contractmaker` (la aplicación corre en
otro proceso, así que mediría 0 y solo ensuciaría el informe) ni el plugin `User` de
NiceGUI, y el modo de importación se pide a mano. Sin el plugin, pytest avisa de que
`main_file` de `pyproject.toml` es una opción desconocida, y el `-W` silencia solo ese
tipo de aviso.

Se comprobó en un proyecto de juguete con pytest dentro de la imagen de la prueba de
concepto:

| Orden | Resultado |
|---|---|
| `pytest` con `--ignore=tests/browser` | no recoge `tests/browser` |
| `pytest tests` con `--ignore=tests/browser` | tampoco |
| `pytest tests/browser` con `--ignore=tests/browser` | lo recoge: una ruta dada a mano gana |

Lo último es lo que hace falta: `tests-browser.sh` no necesita saltarse la exclusión, y
quien ejecute `./tests.sh tests` a mano tampoco recoge la capa.

Alternativas descartadas:

- **`testpaths` con las tres carpetas.** `./tests.sh tests` o `pytest tests` a mano
  recogerían igualmente `tests/browser`.
- **Una marca de pytest (`-m "not browser"`) o `importorskip`.** El `conftest.py` de la capa
  importa Playwright al recogerse, así que el fallo llegaría antes de poder deseleccionar
  nada; y `importorskip` haría que, sin Playwright, la capa se saltara en silencio, justo lo
  que ADR-0021 no quiere.
- **Sacar la capa a otra carpeta de primer nivel.** ADR-0021 ya fija `tests/browser`.

### D2. Etapa `browser` propia sobre `test`, no la imagen oficial de Playwright

La etapa `browser` parte de `test` y añade `libatomic1`, `playwright==1.66.1` (en
`requirements-browser.txt`, con versión exacta: C-ENT-2) y su Chromium, como la de la
prueba de concepto. Va entre `test` y `production`, que sigue la última. Comparte capas
con `test`, se queda en Python 3.14 igual que el resto de imágenes, y la versión de
Playwright es la que se fija aquí y no la que traiga una imagen.

La imagen oficial (`mcr.microsoft.com/playwright/python`) está en ADR-0021 como no
comprobada: sus documentos no dicen ni su tamaño ni si trae Python 3.14. Con otro Python
habría que instalar el nuestro y la ventaja desaparece. Se compara una vez en la
implementación (tamaño, tiempo de construcción y versión de Python) y se anota; si no es
claramente mejor, se queda la propia. Si lo fuera, sería cambiar una línea `FROM`.

Nivel: local. Es una etapa del `Dockerfile`, se deshace con un commit y solo la usan los
tests de navegador. La dependencia externa ya la decidió ADR-0021.

### D3. La imagen de producción se comprueba sin Playwright ni su navegador con la misma técnica que ADR-0017

La etapa `browser` cuelga de `test`, no de `base`, y la de producción cuelga de `base`:
estructuralmente, Playwright no llega a producción. Aun así, `tests.sh` añade un paso tras
el del catálogo de estados que ejecuta
`docker run --rm --entrypoint python contractmaker -c "import importlib.util, sys; sys.exit(importlib.util.find_spec('playwright') is not None)"`
y falla si Playwright está o si el comando no se pudo ejecutar, como el paso de ADR-0017:
una comprobación que pasa por no haber podido correr no sirve.

Otro paso con el patrón `test ! -e` de ADR-0017 comprueba que `/ms-playwright`, el
directorio de los navegadores, no está: un `playwright install` en `base` añadiría más de
1 GB sin que el paquete de Python hiciera falta para notarse.

Alternativa descartada: no comprobarlo porque la estructura del `Dockerfile` ya lo
garantiza. Quien añada un `pip install` a `base` por error lo rompería sin que nada avise,
y es el caso que ADR-0017 ya cubrió para el catálogo de estados.

### D4. Las fixtures de la prueba de concepto se llevan tal cual, con un cambio

`conftest.py` y `serve.py` pasan a `tests/browser/` con la misma profundidad de carpetas,
así que `ROOT = parents[2]` sigue valiendo. El comportamiento que ya describe la spec (un
proceso de la aplicación por test, un directorio de datos temporal, ventana de 1366 × 768,
idioma a elegir, y un error de consola que hace fallar el test) es el de la prueba de
concepto. La app se arranca con el entorno del padre sin `PYTEST_CURRENT_TEST`: con él,
NiceGUI cree que corre bajo su propio test de pantalla y falla con
`KeyError: NICEGUI_SCREEN_TEST_PORT`.

El único cambio es de forma: la prueba de concepto era una carpeta de un solo uso y esto es
parte del repositorio, así que las fixtures se escriben como el resto del código (inglés,
tipos en todas las funciones, Ruff).

### D5. El trabajo de integración continua es independiente y sin caché

`ci.yml` añade el trabajo `browser`, con `runs-on: ubuntu-latest` y
`timeout-minutes: 15` como el de `checks`, que ejecuta `./tests-browser.sh`. No usa
`needs`: los dos corren a la vez y cada uno falla por su lado, que es lo que pide el
scenario «Falla solo la capa de navegador». Sin caché de capas en la primera versión: la
construcción desde cero en el equipo tardó 2 min 20 s, lejos de los 10 minutos de
ADR-0011. Si la medición en GitHub Actions se acerca, se añade la caché después.

### D6. La fixture de la consola se prueba con un pytest en un subproceso

Que un error de consola haga fallar el test depende de un `assert` en el cierre de la
fixture `new_page`, que ningún otro test protege: quitarlo deja los 4 tests en verde. Un
test de `tests/browser` usa `pytester` (`runpytest_subprocess`, porque el Playwright
síncrono no admite otro dentro de su proceso) para ejecutar un test mínimo que escribe
`console.error('boom')` en una página, y comprueba que acaba con un error al cerrarse y que
la salida lleva `boom`. El error sale como `ERROR` del cierre y no como `FAILED`, y la spec
lo dice así.

Los otros dos scenarios que se plantearon, el aislamiento de los datos y el código de
salida distinto de 0, no tienen test: el primero es el alcance de `tmp_path` de pytest y el
segundo es el código de salida de pytest, no código nuestro.

Nivel: local. Es un test de la capa, sin consecuencias para otras historias.

## Risks / Trade-offs

- **Tests inestables en GitHub Actions**, que no es el contenedor local de la prueba de
  concepto → se miden en la integración continua tras el push; el criterio de revisión de
  ADR-0021 (dos tests inestables sin fallo real en E1–E2) ya está escrito.
- **Imagen de 1,5 GB en cada ejecución de la CI** → es lo que mide ADR-0021 y no estorba al
  trabajo `checks`; la caché de D5 queda como salida.
- **`--ignore` en `addopts` lo ven los dos scripts**: si alguien lo quita, `./tests.sh`
  falla en la recogida con un error de importación claro, no en silencio → el scenario
  «tests.sh no ejecuta la capa de navegador» lo cubre.
- **El mutante del teclado** (ADR-0021 lo lista como no comprobado) podría no existir de
  forma natural en el código actual → la tarea de verificación pide buscarlo y, si no hay,
  anotarlo en las notas del ticket sin disimularlo.
- **Versión de Playwright que se queda atrás** → se actualiza a mano con su commit; no se
  añade un bot de actualizaciones por un solo paquete.

## Open Questions

Ninguna que cambie las specs, el enfoque o las tareas. Si las reglas de la rama `main` de
GitHub deben exigir el trabajo `browser` lo decide la persona a mano, fuera del código
(última condición de I1-T1).
