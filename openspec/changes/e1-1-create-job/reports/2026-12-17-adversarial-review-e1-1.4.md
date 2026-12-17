# Revisión adversarial · e1-1-create-job · E1-1.4

**Fecha:** 17/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 1 Major, 5 Minor)

Revisión del ticket E1-1.4 (grupo 2 de `tasks.md`). El Major y los cinco Minor están
resueltos; el ticket puede ir a pull request.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | El test del índice no comprueba que estén todos los estados | Arreglado (7aa87ea) |
| AR-2 | Minor | Confirmado | El test de `components.sh` no comprueba qué imagen arranca | Arreglado (635b656) |
| AR-3 | Minor | Confirmado | El buscador de colores no ve `color="red"` ni todas las clases de color de Tailwind | Arreglado (81bd3d4) |
| AR-4 | Minor | Dudoso | El tema no llega a una subclase de `ui.input` definida antes de `apply_theme()` | Resuelto en la decisión 8 de `design.md` (d980c32) |
| AR-5 | Minor | Dudoso | El catálogo no filtra el `Host`, a diferencia de la herramienta | Resuelto en la decisión 7 de `design.md` (d980c32) |
| AR-6 | Minor | Confirmado | La comprobación de producción de `tests.sh` da por bueno cualquier fallo de `docker run` | Arreglado (23b6967) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible; «Dudoso», la
evidencia es real, pero el fallo depende de algo que no está escrito en el cambio de
OpenSpec, el PRD o un ADR. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-1.4-theme-state-catalog`; cambio `openspec/changes/e1-1-create-job`; ticket
  E1-1.4 de `docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md`.
- Rango revisado: `cabb9ca..48589f7`. Los números de línea de este informe son los de
  `48589f7`.
- Solo el grupo 2 de `tasks.md`; los grupos de E1-1.2 y E1-1.3 quedan fuera.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `48589f7` | Verde: Ruff sin avisos, 227 tests, cobertura del 100 % de `contractmaker/`, prueba de humo y comprobación de que la imagen de producción no lleva `/app/dev` |
| Lectura de NiceGUI 4.1.0 en la imagen de test | `app.reset()` vuelve a crear la configuración y los colores; `applyColors` genera `.text-muted`; `_default_props` se copia al definir una subclase |
| Mutantes M1 a M5 en un worktree temporal, con `./tests.sh` | M1 y M2 sobreviven; M3, M4 y M5 mueren |
| El buscador de colores con `color="red"`, `.props("color=deep-orange")`, `.style("color: red")`, `hsl(...)` y `ring-red-500` | No encuentra ninguno |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · El test del índice no comprueba que estén todos los estados (Major, confirmado)

- **Evidencia:** el scenario «Índice del catálogo» pide un enlace por cada estado, pero
  `tests/ui/test_component_catalog.py:19-20` solo comprueba 2 de los 6. El test que abre
  cada estado los saca del propio índice, y nada compara los estados del docstring de
  cada componente con el catálogo, como pide C-UI-5. El mutante M2, que quita «con
  encargos» de `CATALOG`, sobrevive.
- **Fallo:** un estado nuevo que se declara en el docstring y se olvida en el catálogo, o
  uno que se borra al reorganizar, deja la CI en verde, y la revisión a mano C-UI-6 no lo
  ve.
- **Arreglo:** `7aa87ea` añade un test que lee la línea «States (in the state catalog):
  …» del docstring de cada componente de `contractmaker/ui/` y la compara con los
  enlaces del índice. Comprobado: falla si falta «con encargos» en el catálogo o en el
  docstring de `JobList`.

### AR-2 · El test de `components.sh` no comprueba qué imagen arranca (Minor, confirmado)

- **Evidencia:** `tests/integration/test_components_script.py:57-64` no mira la imagen de
  `run` ni la etiqueta de `build`. El mutante M1, que arranca `contractmaker` en vez de
  `contractmaker:test` (`components.sh:21`), sobrevive.
- **Fallo:** el script arrancaría la imagen de producción, que no tiene `dev/`, y el
  catálogo no llegaría a arrancar.
- **Arreglo:** `635b656` comprueba que la imagen de `run` es la etiqueta que `build`
  recibe en `--tag`. Comprobado: M1 muere.

### AR-3 · El buscador de colores no ve `color="red"` ni todas las clases de color de Tailwind (Minor, confirmado)

- **Evidencia:** el patrón de `tests/ui/test_theme.py:22-26` solo cubre los hexadecimales,
  `rgb(`/`rgba(` y `text-`, `bg-` y `border-` con nombre de color. No encuentra el
  parámetro `color=` de NiceGUI, la prop `color=`, la propiedad CSS `color:`, `hsl(`
  ni utilidades como `ring-` o `fill-`. El test del buscador no tenía casos de `bg-` ni
  de `border-`.
- **Fallo:** un `ui.button("Eliminar", color="red")`, la forma más habitual en NiceGUI,
  pinta un rojo que no es el del tema y la CI sigue en verde, aunque C-UI-4 se comprueba
  solo en la CI.
- **Arreglo:** `81bd3d4` amplía el patrón a `hsl(`/`hsla(`, a las utilidades de color de
  Tailwind y a un nombre de color dado a `color` con `=` o `:`. El test del buscador
  pasa a tener un caso por cada forma, y otro test comprueba que los nombres semánticos
  no cuentan. Comprobado: un `color="red"` en `job_list.py` hace fallar el test.

### AR-4 · El tema no llega a una subclase de `ui.input` definida antes de `apply_theme()` (Minor, dudoso)

- **Evidencia:** NiceGUI copia `_default_props` al definir una subclase, como dice el
  comentario de `contractmaker/ui/theme.py:29`. `apply_theme()` se llama después de los
  imports, y la decisión 8 describía `DateField` como «un `ui.input` con máscara», sin
  decir si es una subclase.
- **Fallo:** en E1-1.3, un `DateField` que heredara de `ui.input` saldría sin `outlined
  dense`, distinto de «Cliente» y «Proyecto», y solo lo vería la revisión a mano.
- **Por qué es dudoso:** depende de cómo se escriba `DateField`, que no estaba decidido.
- **Resolución:** `d980c32` escribe en la decisión 8 que las piezas base contienen los
  elementos de NiceGUI en lugar de heredar de ellos, y que un test del tema comprueba que
  `DateField` tiene el aspecto de los demás campos. Ese test se escribe en E1-1.3.

### AR-5 · El catálogo no filtra el `Host`, a diferencia de la herramienta (Minor, dudoso)

- **Evidencia:** `dev/component_catalog.py:96-101` no añade el `TrustedHostMiddleware` que
  `contractmaker/app.py:19` usa por ADR-0013. Se publica solo en `127.0.0.1:8081`.
- **Fallo:** con el catálogo arrancado, una web podría leerlo con un ataque de *DNS
  rebinding*. Solo vería datos fijos de ejemplo, porque no se monta ningún directorio.
- **Por qué es dudoso:** ningún documento decía si el catálogo necesita el filtro.
- **Resolución:** `d980c32` escribe en la decisión 7 que el catálogo no lleva el filtro
  porque no expone datos del diseñador, y que lo necesitaría si algún día los mostrara.

### AR-6 · La comprobación de producción de `tests.sh` da por bueno cualquier fallo de `docker run` (Minor, confirmado)

- **Evidencia:** `tests.sh:52` usaba `if docker run --rm contractmaker test -e /app/dev`:
  cualquier código distinto de 0 contaba como «no está». La decisión 7 decía
  `test ! -e /app/dev`, que falla si el comando no se puede ejecutar.
- **Fallo:** con una imagen ausente o un `ENTRYPOINT` futuro que se tragara los
  argumentos, la comprobación pasaría aunque `dev/` estuviera en producción.
- **Arreglo:** `23b6967` usa `docker run --rm --entrypoint test contractmaker ! -e
  /app/dev` y falla si no da 0. Comprobado: pasa con la imagen de producción y falla con
  la de test y con una imagen que no existe. La decisión 7 se actualizó en `d980c32`.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| M1: `run` con la imagen `contractmaker` en vez de `contractmaker:test` | `components.sh:21` | Sí | Sobrevivía; muere tras `635b656` (AR-2) |
| M2: quitar el estado «con encargos» de `CATALOG` | `dev/component_catalog.py:53` | Sí | Sobrevivía; muere tras `7aa87ea` (AR-1) |
| M3: el estado «vacío» de `NewJobForm` lanza `ValueError` al pintarse | `dev/component_catalog.py:49` | Sí | Muere, con el nombre del estado |
| M4: `COPY dev/ dev/` en la etapa `base` | `Dockerfile:15` | Sí | Muere: falla la comprobación de producción |
| M5: el catálogo no llama a `apply_theme()` | `dev/component_catalog.py:97` | Sí | Muere: `'#5898d4' == '#1f5f8b'` |
| Quitar `muted` o cambiar un color de la paleta | `contractmaker/ui/theme.py:22-28` | No | Razonado: muere por el test de los colores semánticos |
| Quitar `dense` de `FIELD_PROPS` o `ui.textarea` del bucle | `contractmaker/ui/theme.py:15,31` | No | Razonado: muere por el test de aspecto |
| `--publish 127.0.0.1:8081:8081` → `8081:8081` | `components.sh:20` | No | Razonado: muere |
| `(text\|bg\|border)` → `(text)` en el buscador | `tests/ui/test_theme.py:25` | No | Razonado: sobrevivía; tras `81bd3d4` hay casos de `bg-` y `border-` (AR-3) |
| Un estado que pinta otro contenido o nada | `dev/component_catalog.py` | No | Razonado: sobrevive salvo en «nombre largo». Es el riesgo que aceptan el ticket y ADR-0017; lo cubre la revisión a mano C-UI-6 |

## Descartados

Ninguno.

## Lo que se intentó refutar y resistió

- **Aislamiento del tema entre tests:** NiceGUI reinicia la configuración y los colores
  en cada test, y el test del tema restaura el aspecto por defecto. El tema del catálogo
  no llega a los tests de la herramienta.
- **`text-muted`:** `muted` es un color propio y NiceGUI genera su clase.
- **N-HAB-2:** ni `contractmaker/` ni `main.py` llaman a `apply_theme()`; la herramienta
  no cambia de aspecto en este ticket.
- **La herramienta no muestra el catálogo:** responde 404, y `main.py` no importa `dev/`.
- **El catálogo no está en producción y no toca datos del diseñador:** M4 muere, y el
  catálogo usa `InMemoryJobRepository` sin montar ningún directorio.
- **Un estado que deja de pintarse:** M3 muere y el fallo nombra el componente y el
  estado.
- **Fechas, dinero, persistencia y configuración:** el cambio no los toca; el reloj del
  catálogo tiene zona horaria.
- **Privacidad:** no hay emails, IBAN ni firmas; los nombres de ejemplo ya están en el
  glosario.
- **Reglas de `CLAUDE.md`:** anotaciones de tipo, inglés en el código y castellano en
  los textos visibles, cada test cita su ADR o condición, y la documentación de C-ENT-3
  está al día.
