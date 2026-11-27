# ADR-0004 · Python 3.14 con NiceGUI

**Fecha:** 28/11/2026 · **Estado:** Aceptado · **Decisión:** D-4 · **Nivel:** Fundacional

## Contexto

Con la aplicación web local (ADR-0002) y un solo proceso con la interfaz dirigida desde
el servidor y capas separadas (ADR-0003), hay que elegir el lenguaje y el framework de
interfaz. Condiciona la persistencia (D-5) y las decisiones transversales.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — clases con responsabilidades separadas,
interfaz por componentes reutilizables; F-3 — el equipo domina Python y C++ con Qt/QML;
F-4 — Docker en local, en marcha en 15 minutos o menos; F-5 — que se pueda probar bien;
F-8 — céntimos exactos; F-10 — cada cambio se guarda solo; F-11 — recalcular en
1 segundo o menos.
Decisiones previas que limitan: ADR-0002 — aplicación web local, que deja prácticamente
fuera C++ con Qt/QML de escritorio; ADR-0003 — el framework debe dirigir la interfaz
desde el servidor en un solo proceso, con eventos por campo y actualización parcial;
construir la interfaz con clases de componentes que se componen en vistas; y probar la
interfaz de forma automática.
Condiciones que debe respetar: D-9 — aritmética decimal exacta; D-10 — probar los
cálculos y el contrato sin la interfaz, y la interfaz de forma automática; D-11 —
generar el PDF en local, dentro del contenedor, en 10 segundos o menos; D-12 — tests
sin intervención, dentro del contenedor; D-5, D-6, D-7 y D-8 — que sigan abiertas.

**Lenguaje:** Python, el que domina el equipo (F-3), en la versión 3.14, que está en
fase de corrección de errores con soporte hasta octubre de 2030. La 3.15 es la más
reciente (3.15.2, del 25/10/2026), pero es de octubre y no se comprobó que los
frameworks la admitan. Las opciones que siguen son de framework.

## Opciones consideradas

### A. NiceGUI 4.1.0

Toda la lógica de la interfaz vive en Python; los eventos llegan al servidor por
WebSocket y cada elemento se actualiza en el navegador.

- **A favor:** F-16, documenta los componentes propios como subclases de `ui.element` o
  de los componentes existentes, que se componen anidándolos; F-5, el fixture `User` de
  pytest prueba la interfaz sin navegador; F-10, `.on('blur', ...)` para confirmar al
  salir del campo; F-1 y F-3, todo en Python; F-4, solo paquetes de Python en la imagen.
- **En contra:** F-2, la versión 4 es de noviembre de 2026 y puede traer cambios
  recientes; F-1, el equipo no lo ha usado.

### B. Streamlit 1.67.0

- **A favor:** F-1, el equipo ya lo conoce; F-2, es maduro y estable; F-5, `AppTest`
  prueba la aplicación sin navegador; F-10, los campos confirman al perder el foco.
- **En contra:** F-16, el script se vuelve a ejecutar de arriba abajo con cada
  interacción y no hay guía oficial para organizar la interfaz en clases de
  componentes: empuja hacia las pantallas enteras en un script que el diseñador quiere
  evitar; F-11, cada cambio reejecuta el script, salvo con fragments.

### C. Flet 1.1.4

- **A favor:** F-16, controles propios como clases; F-10, `on_blur` en los campos; en
  modo web dinámico, Python corre en el servidor.
- **En contra:** F-5 y F-4, los tests de integración necesitan el SDK de Flutter y un
  dispositivo destino; F-2, ha tenido cambios incompatibles en versiones menores; F-1,
  su modelo de controles al estilo de Flutter es nuevo para el equipo.

## Decisión

A: Python 3.14 con NiceGUI. El motivo principal son F-16 y F-5 sin perder F-1: es el
único candidato que documenta la forma de trabajar que pide el diseñador (componentes
como clases que se componen en vistas), se prueba sin navegador y deja todo en Python y
en un solo proceso, como fija ADR-0003. La prueba de concepto confirmó las capacidades
que no se podían dar por buenas sobre el papel (ver Verificación).

Streamlit sería la opción correcta si F-1 pesara mucho más que F-16, por ser conocido y
maduro. Flet lo sería si la herramienta tuviera que empaquetarse también como aplicación
de escritorio o móvil.

## Consecuencias

- **Buenas:** una sola base de código en Python; la interfaz se escribe en clases de
  componentes y se prueba con pytest dentro del contenedor, sin navegador; los cálculos
  usan `decimal` de la biblioteca estándar.
- **Malas:**
  - la capa de interfaz queda ligada a NiceGUI, una versión mayor muy reciente; cambiar
    de framework obligaría a rehacerla, aunque no el dominio ni la persistencia
    (ADR-0003);
  - NiceGUI escucha por defecto en `0.0.0.0`: es lo necesario dentro del contenedor, y
    que solo se acceda desde el equipo depende de cómo publique Docker el puerto (D-7);
  - `ROUND_HALF_UP` no es el redondeo por defecto de `decimal`: hay que fijarlo.
- **Sobre las decisiones aplazadas:**
  - D-5, D-6, D-7 y D-8: quedan abiertas.
  - D-9: su condición se cumple con `decimal` y `ROUND_HALF_UP`; falta decidir cómo se
    representan y redondean los importes.
  - D-10 y D-12: sus condiciones se cumplen; los tests del dominio, de la interfaz (con
    `User`) y del PDF corren sin intervención dentro del contenedor.
  - D-11: su condición se cumple con Jinja2 y WeasyPrint en el contenedor; la decisión
    sigue pendiente (ver la nota de D-11 en el mapa).

## Qué haría cambiar la decisión

Que una versión 4.x de NiceGUI rompa la API de componentes o del fixture `User` durante
el desarrollo sin una migración asumible; o que una vista real del producto no consiga
recalcular en 1 segundo o menos con 10 entregables y 12 órdenes (RNF-5), o pierda
cambios confirmados (RNF-7).

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Python 3.15.2 es la última versión; 3.14 en corrección de errores hasta 2030-10 | https://www.python.org/downloads/, https://devguide.python.org/versions/ | 27/11/2026 |
| `decimal`: representación exacta y `ROUND_HALF_UP`, que no es el modo por defecto | https://docs.python.org/3/library/decimal.html | 27/11/2026 |
| NiceGUI 4.1.0 (24/11/2026; 4.0.0 del 04/11/2026), licencia MIT | https://pypi.org/project/nicegui/, https://github.com/zauberzeug/nicegui/releases | 27/11/2026 |
| NiceGUI: lógica de interfaz en Python, componentes como subclases de `ui.element` | https://nicegui.io/documentation, https://nicegui.io/documentation/element | 27/11/2026 |
| NiceGUI: `.on('blur', ...)` y eventos genéricos | https://nicegui.io/documentation/input, https://nicegui.io/documentation/generic_events | 27/11/2026 |
| NiceGUI: fixture `User` sin navegador y fixture `Screen` | https://nicegui.io/documentation/section_testing | 27/11/2026 |
| NiceGUI: `ui.run` con `host` `0.0.0.0` y `port` 8080 por defecto | https://nicegui.io/documentation/run, https://nicegui.io/documentation/section_configuration_deployment | 27/11/2026 |
| Streamlit 1.67.0: el script se reejecuta; fragments; confirmación al perder el foco; `AppTest` | https://github.com/streamlit/streamlit/releases, https://docs.streamlit.io/develop/concepts/architecture/architecture, https://docs.streamlit.io/develop/concepts/architecture/fragments, https://docs.streamlit.io/develop/api-reference/widgets/st.text_input, https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest | 27/11/2026 |
| Streamlit: sin guía oficial para organizar la interfaz en clases de componentes | https://docs.streamlit.io/develop/concepts/design/custom-classes, https://docs.streamlit.io/develop/concepts/custom-components/overview | 27/11/2026 |
| Flet 1.1.4 (26/11/2026), Apache-2.0; web dinámica; controles como clases; `on_blur` | https://pypi.org/project/flet/, https://flet.dev/docs/publish/web/dynamic-website/, https://flet.dev/docs/cookbook/custom-controls, https://flet.dev/docs/controls/textfield | 27/11/2026 |
| Flet: `flet test` necesita el SDK de Flutter; política de cambios incompatibles | https://flet.dev/docs/getting-started/integration-testing, https://flet.dev/docs/updates/compatibility-policy | 27/11/2026 |
| La imagen `python:3.14-slim` instala NiceGUI 4.1.0, Jinja2 3.1.6 y WeasyPrint 70.0 | prueba de concepto, rama `poc/d4-nicegui` | 27/11/2026 |

- **No comprobado:** que NiceGUI admita Python 3.15; la licencia de Streamlit.
- **POC:** rama `poc/d4-nicegui` (commit 628a30f), sin fusionar; límite de 2 días. Se
  hizo en menos de ese límite, dentro de la imagen Docker publicada solo en `127.0.0.1`:
  1. Vista con dos clases de componente (entregable y fila de orden), 10 entregables ×
     12 órdenes: recalcular y guardar tarda unos 16 ms en el servidor, y el diseñador
     vio los totales actualizarse al instante al salir del campo. Tras forzar el cierre
     del contenedor, los cambios confirmados seguían guardados; también lo escrito sin
     salir del campo, porque pasar a otra ventana ya hace perder el foco. Desde la IP de
     red del equipo no responde. **Pasa.**
  2. 28 tests (dominio con las aceptaciones de RF-15, RF-17 y RF-18, interfaz con
     `User` y PDF) dentro del contenedor, sin navegador; el diseñador da por bueno el
     estilo de los tests de interfaz. **Pasa.**
  3. Plantilla HTML con Jinja2 convertida a PDF con WeasyPrint, con firma de ejemplo:
     0,3 a 0,6 s en las 20 variantes de RNF-4 (1 a 10 entregables, con y sin notas de
     200 caracteres), sin defectos en la revisión visual del diseñador. **Pasa**, con lo
     anotado en D-11.

  El diseñador da por bueno el estilo de las clases de componentes y de la vista (F-16).
