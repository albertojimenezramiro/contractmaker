# ADR-0017 · Tema único y catálogo de estados de la interfaz

**Fecha:** 16/12/2026 · **Estado:** Aceptado · **Decisión:** D-13 · **Nivel:** Transversal

## Contexto

La interfaz la escribe sobre todo un agente, ticket a ticket. Sin un vocabulario cerrado,
cada pantalla nueva inventa sus colores, sus tamaños y sus estados, y la herramienta deja
de parecer una sola: un riesgo directo para RNF-2. La [guía de interfaz](../../interfaz.md)
fija el tema, las piezas, los patrones y el tono. Este ADR decide lo técnico que la guía
necesita para cumplirse: dónde vive el tema, cómo se comprueba que nadie se lo salta, y
cómo se declaran y se miran los estados de cada componente.

Lo que pide el PRD: RNF-2, uso sin instrucciones; RNF-9, 1366 × 768 sin desplazamiento
horizontal; RNF-10, castellano con formatos españoles.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — que se pueda mantener y ampliar; F-16 — interfaz por componentes reutilizables;
F-5 — que se pueda probar bien; F-4 — Docker en local, sin servicios externos; F-13 —
1366 × 768, castellano.
Decisiones previas que limitan: ADR-0004 — NiceGUI, con los componentes como clases;
ADR-0010 — tests en tres niveles, sin navegador, y cada test cita el RF, RNF o ADR que
prueba; ADR-0013 — la herramienta solo se abre desde el equipo.
Condiciones que debe respetar: que el producto no muestre nada de desarrollo; que todo
corra dentro del contenedor con `./tests.sh`.

## Opciones consideradas

### Dónde vive el tema

- **Un módulo `ui/theme.py`.** La paleta en hexadecimal, escrita una sola vez; los
  colores semánticos de Quasar con `app.colors()`; el aspecto por defecto de cada
  elemento con `default_props()`. A favor: F-2, un cambio de aspecto se hace en un solo
  sitio; F-1, NiceGUI ya trae los mecanismos. En contra: ninguno relevante.
- **Clases y colores en cada componente.** A favor: nada que preparar. En contra: F-2,
  el mismo color repetido en muchos sitios, sin saber cuál significa qué.

### Cómo se comprueba que no hay colores fuera del tema

- **Un test que busca colores literales** (`#…`, `rgb(…)`) y clases de color de Tailwind
  en `contractmaker/ui/` fuera de `theme.py`. A favor: F-5, falla en la CI. En contra:
  una expresión regular puede dar algún falso positivo, por ejemplo un `#` en un texto.
- **Solo la revisión.** A favor: nada que mantener. En contra: depende de que el
  revisor lo vea.

### Dónde se ven los estados de cada componente

#### A. Solo tests en `tests/ui`

- **A favor:** F-1, nada nuevo.
- **En contra:** los estados raros solo se ven reproduciéndolos en la aplicación; la
  revisión manual de RNF-9 y de accesibilidad se hace a ciegas.

#### B. Una página de desarrollo dentro de la aplicación, activada con una variable de entorno

- **A favor:** un solo programa.
- **En contra:** mete en el producto un interruptor que solo sirve para desarrollar y
  que se puede quedar encendido; mezcla datos fijos con la base de datos real.

#### C. Un programa aparte, el catálogo de estados

`dev/component_catalog.py` arranca NiceGUI solo con una página que pinta cada componente
en cada uno de sus estados, con datos fijos y el repositorio en memoria. Se lanza con
`./components.sh` en el puerto 8081.

- **A favor:** F-16 y F-5, los estados se declaran una vez y un test los abre todos con
  la fixture `user` (marca `nicegui_main_file`); F-2, el producto no puede mostrarlo
  porque `main.py` no lo importa; la revisión manual se hace sobre todos los estados.
- **En contra:** un programa y un script más que mantener; un estado nuevo hay que
  añadirlo al catálogo.

### Regresión visual y accesibilidad automáticas

- **Capturas comparadas con una línea base y comprobación automática de accesibilidad.**
  A favor: detectan cambios de aspecto y fallos de accesibilidad sin mirar. En contra:
  F-4 y ADR-0010, necesitan un navegador real dentro del contenedor; fallan sin motivo por
  las fuentes y los tiempos de carga; F-1, mantener las líneas base.
- **Revisión manual sobre el catálogo**, con una lista corta, y el contraste de la paleta
  calculado una vez. A favor: F-1, sin herramientas nuevas. En contra: depende de una
  persona.

## Decisión

El tema en `ui/theme.py`, un test que prohíbe colores fuera de él, y los estados en un
programa aparte (C) con un test que los abre todos. La regresión visual y la
accesibilidad automáticas quedan fuera; las cubre la revisión manual de la guía. El
motivo principal es F-16 y F-5 sin perder F-1: el catálogo convierte la lista de estados
en algo que se ejecuta y se mira, con lo que NiceGUI ya trae y sin navegador.

- **Tema:** solo `theme.py` escribe valores de color; el resto usa los nombres
  semánticos de la guía (`primary`, `negative`, `warning`, `positive`, `muted`).
- **Catálogo:** cada componente lista sus estados en su docstring, y el catálogo los
  pinta con el tema. Una pieza base nueva la aprueba el usuario (C-UI-5).
- **Tests:** el de colores y el del catálogo citan este ADR (ADR-0010).

A sería la opción correcta si la interfaz tuviera pocas pantallas y pocos estados. Las
capturas automáticas lo serían si la interfaz cambiara a menudo de aspecto o tuviera
varios temas.

## Consecuencias

- **Buenas:** el aspecto se cambia en un sitio; un color inventado hace fallar la CI;
  los estados raros se abren con un clic; las comprobaciones manuales de C-UI-3 y C-UI-6
  se hacen sobre el catálogo.
- **Malas:**
  - el catálogo solo comprueba que cada estado se pinta, no que se vea bien;
  - un programa, un script y un test más;
  - la regresión visual no está automatizada: un cambio de aspecto no querido solo se ve
    al mirar.
- **Sobre las decisiones aplazadas:**
  - D-11: queda abierta; no le afecta (el PDF no usa el tema de la interfaz).

## Qué haría cambiar la decisión

Que aparezcan regresiones de aspecto que la revisión manual no detecta (se pasa a
capturas automáticas con un navegador en el contenedor); que el test de colores dé falsos
positivos a menudo (se pasa a revisión); o que mantener el catálogo al día cueste más que
lo que detecta (se pasa a A).

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| `app.colors()` y `ui.colors()` fijan los colores de Quasar y admiten colores propios (desde NiceGUI 2.2.0) | código de NiceGUI 4.1.0, `elements/colors.py` y `app/app.py` | 16/12/2026 |
| `default_props()`, `default_classes()` y `default_style()` fijan el aspecto por defecto de cada clase de elemento | código de NiceGUI 4.1.0, `element.py` | 16/12/2026 |
| NiceGUI sirve Roboto desde su propio paquete, sin internet | código de NiceGUI 4.1.0, `static/fonts.css` | 16/12/2026 |
| La marca `nicegui_main_file` permite a un test usar otro fichero principal que `main.py` | código de NiceGUI 4.1.0, `testing/general_fixtures.py` | 16/12/2026 |
| Contraste con el blanco de los colores de la paleta, de 5,13 a 6,84 (mínimo 4,5) | fórmula de luminancia relativa de WCAG 2, calculada | 16/12/2026 |

- **No comprobado:** que el test del catálogo funcione con la marca `nicegui_main_file` y
  la fixture `user` del proyecto; que `dev/` entre en la imagen. Se comprueban en E1-1.4.
