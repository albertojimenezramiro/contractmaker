# I1-T1 · Capa de tests con navegador real

**Estado:** hecho, a falta de la decisión de la persona sobre las reglas de la rama `main`
**Origen:** [I1 · Tests con navegador real](../README.md)
**Depende de:** — (ADR-0021 aceptado y fusionado)
**Cambio de OpenSpec:** `openspec/changes/archive/2026-12-21-i1-t1-browser-tests`
**Naturaleza:** Habilitador · **Capas:** Entorno
**Talla:** M. Lo difícil ya está probado en la prueba de concepto; lo nuevo es repartirlo
entre la imagen, dos scripts, la integración continua y la configuración de pytest sin
romper `./tests.sh`.
**Riesgo:** medio
**Nota de riesgo:** que `tests/browser` entre en `./tests.sh` (el `testpaths` actual lo
recogería y fallaría sin Playwright en la imagen de test); que el trabajo nuevo supere los
10 minutos de ADR-0011; y que algún test salga inestable en GitHub Actions, que no es el
contenedor local de la prueba de concepto.
**Definición de terminado:** proyecto + N-HAB-1, N-HAB-2 + C-ENT-1, C-ENT-2, C-ENT-3

## Qué

La capa de tests con navegador real que decide ADR-0021, con los 4 tests de la prueba de
concepto movidos a `tests/browser` y uno que prueba la fixture de la consola, ejecutable con `./tests-browser.sh` en el equipo y en
la integración continua, sin cambiar `./tests.sh` ni la imagen de producción.

Desbloquea los tickets de E2 en adelante cuyos criterios solo un navegador comprueba: los
números con coma al escribirlos, el foco, el teclado y 1366 × 768 (C-UI-3, N-FUN-2).

## Terminado cuando

- [x] `./tests-browser.sh` pasa en el equipo y en la integración continua con los 5 tests
  (ADR-0021). *En el equipo, 5 de 5 ejecuciones; en GitHub Actions, el trabajo `browser`
  pasó en el push de `683bccc`.*
- [x] `./tests.sh` sigue en verde, con la cobertura del 100 %, sin ejecutar `tests/browser`
  y sin Playwright en su imagen (ADR-0021, C-ENT-1). *Tareas 1.2 a 1.6: 520 tests, 100 %,
  también con `./tests.sh tests`.*
- [x] La imagen de producción no lleva Playwright ni su navegador (`/ms-playwright`), y
  `tests.sh` lo comprueba como hace con el catálogo de estados (ADR-0017). *Tareas 1.6 y 1.15,
  cada una con su mutante en `base`.*
- [x] El test del doble clic falla sin la corrección de AR-1, y el del teclado falla si la
  casilla pierde el foco (mutantes; ADR-0021). *Tarea 1.9: tabla de mutantes más abajo.*
- [x] Se anota cuánto tardan la construcción y la ejecución en GitHub Actions
  (ADR-0021, ADR-0011). *En el equipo: tarea 1.11. En GitHub Actions: ver más abajo.*
- [x] Se compara una vez con la imagen oficial de Playwright (tamaño, tiempo y si trae
  Python 3.14) y se anota el resultado; si no es claramente mejor, se queda la imagen
  propia (ADR-0021). *Tarea 1.10: la oficial trae Python 3.12 y pesa un 60 % más; se queda
  la propia.*
- [x] La §1.4 del `README.md` y «Comandos» de `CLAUDE.md` dicen cómo se ejecutan estos
  tests (C-ENT-3). *Tarea 1.8, probado desde un clon limpio de la rama.*
- [ ] *(De la persona, a mano)* decidir si el trabajo nuevo se exige en las reglas de la
  rama `main` de GitHub.

## Revisión adversarial

Sí, sobre los commits del ticket: no entrega funcionalidad, pero tiene código de entorno
que puede romper la integración continua, y sus tests se prueban con mutantes.

## Notas de la implementación

### Mutantes (tarea 1.9, 21/12/2026)

Cada mutante es una copia de `contractmaker/` montada sobre la de la imagen `browser`, sin
tocar el repositorio; se ejecutó solo el test que corresponde.

| Mutante | Test que falla | Mensaje |
|---|---|---|
| Quitar el filtro del segundo clic de «Quitar» (`js_handler=_NOT_THE_SECOND_CLICK`) | el del doble clic | quedan 4 «Quitar» en vez de 5 |
| Una etiqueta de 400 caracteres sin saltos en la página del encargo | el del desplazamiento | `/encargo/20260031: scrollWidth 2816 > clientWidth 1366` |
| Intercambiar día y mes en `parse_date` | el del navegador en inglés | `2027-05-02 != 2027-02-05` |
| Recrear la casilla al marcarla, en el mismo sitio | el del teclado | `document.activeElement` ya no es una casilla (`None == 'checkbox'`) |
| `console.error('boom from the page')` en la página del encargo | el del teclado, que la visita | error al cerrar el test: `['boom from the page'] == []` |

- El teclado sí tiene mutante: el que ADR-0021 dejaba como no comprobado.
- Un error de consola sale como `ERROR` del test al cerrarse (`1 passed, 1 error`), no como
  `FAILED`. El código de salida del script es distinto de 0 igualmente.

### Imagen propia o la oficial de Playwright (tarea 1.10, 21/12/2026)

| | Etapa `browser` propia | `mcr.microsoft.com/playwright/python:v1.66.1-noble` |
|---|---|---|
| Tamaño | 1,53 GB | 2,49 GB |
| Tiempo | 2 min 19 s construirla desde cero | 60 s descargarla, sin contar lo que falta |
| Python | 3.14.10, el del proyecto | 3.12.3 |
| Navegadores | solo Chromium | Chromium, Firefox y WebKit |

La oficial no trae Python 3.14, que exige el proyecto (`requires-python >= 3.14`): habría
que instalarlo encima con sus dependencias y la ventaja de tiempo desaparece. Pesa un 60 %
más por los otros dos navegadores, que ADR-0021 deja fuera. **Decisión: se queda la etapa
propia (D2).** La imagen oficial descargada para la comparación se borró del equipo.

### Tiempos y estabilidad en el equipo (tarea 1.11, 21/12/2026)

| Medida | Resultado |
|---|---|
| Construir la etapa `browser` sin caché (`docker build --no-cache`) | 190 s |
| Tamaño de la imagen `browser` | 1,53 GB (la de test, 253 MB) |
| Cinco ejecuciones seguidas de `./tests-browser.sh`, con la imagen ya construida | 5 de 5 en verde, 4 tests; pytest tarda de 10,4 a 10,6 s y el script entero, de 12,7 a 13,0 s |

En GitHub Actions: ver la sección siguiente.

### Definición de terminado (tarea 1.12, 21/12/2026)

| Condición | Evidencia |
|---|---|
| P-1 | Pasa `./tests.sh` en el equipo (520 tests, 100 %, y las dos comprobaciones de la imagen de producción). **Pendiente del primer push**: ver `checks` y `browser` en GitHub |
| P-2 | `test_every_test_cites_what_it_tests` recorre también `tests/browser` y pasa; los 4 tests citan RF-9, RNF-9, RNF-10 y RF-12 |
| P-3 | Pendiente: `/adversarial-review` tras la verificación |
| P-4 | Una tarea, un commit con ámbito `I1-T1`: 1.1 a 1.11 hechas y marcadas; 1.12 y 1.13 con este commit y el siguiente |
| P-5 | El diff contra `main` no tiene firmas, IBAN ni emails reales (las únicas coincidencias son `@pytest.fixture`) |
| P-6 | No se añade ningún término de dominio al código |
| N-HAB-1 | El ticket dice que desbloquea los tickets de E2 en adelante que solo un navegador comprueba, y lo que entrega tiene sus 4 tests y la comprobación de la imagen de producción |
| N-HAB-2 | `git diff main -- contractmaker main.py start.sh` está vacío: nada visible para el usuario |
| C-ENT-1 | `ci.yml` solo ejecuta `./tests.sh` y `./tests-browser.sh`, cada uno en su trabajo, sin `needs` |
| C-ENT-2 | `requirements-browser.txt` fija `playwright==1.66.1`; lo demás viene de `requirements-test.txt` |
| C-ENT-3 | La §1.4 del `README.md` (apartado «Tests con navegador real»), su árbol de ficheros y §2.4, y «Comandos» de `CLAUDE.md` |

### Después de la revisión adversarial (tarea 1.16, 21/12/2026)

La revisión pidió un test de la fixture de la consola (tarea 1.14) y la comprobación de
`/ms-playwright` (tarea 1.15), y los dos entran después de las tareas 1.9, 1.11 y 1.12. Por eso:

- **Tests:** son 5 y no 4. `./tests-browser.sh` pasa con 5 en unos 12 s. El test nuevo falla
  si se quita el `assert errors == []` de la fixture (mutante ejecutado), y el paso nuevo de
  `tests.sh` falla con un `RUN mkdir /ms-playwright` en `base` (mutante ejecutado). Los
  mutantes de la tabla anterior no se repitieron: el código que prueban no ha cambiado.
- **Tiempos y definición de terminado:** las cifras de la tarea 1.11 son de antes del test
  nuevo, que añade unos 2 s a la ejecución; la definición de terminado de la tarea 1.12
  no cambia por ello.
- **Año del test en inglés:** pasó a leer el número completo de la URL en vez de fijar 2026
  (R-1 de la revisión). Se comprobó con el reloj de la aplicación en 2027.

### Tiempos en GitHub Actions (21/12/2026)

Push de `683bccc`, con los dos trabajos a la vez (`ubuntu-latest`, sin caché de capas):

| Trabajo | Resultado | Tiempo |
|---|---|---|
| `checks` (`./tests.sh`) | pasa | 1 min 9 s |
| `browser` (`./tests-browser.sh`, construcción de la imagen incluida) | pasa, 5 tests | 2 min 1 s |

Como corren en paralelo, el pull request espera unos 2 minutos, muy por debajo de los
10 minutos de ADR-0011, y la construcción de la imagen sin caché no hace falta optimizarla
(D5). Una sola ejecución no mide la estabilidad: ADR-0021 la vigila en E1 y E2.
