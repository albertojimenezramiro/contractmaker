# Design

## Context

- El texto de la página de error está escrito en la librería (`nicegui/error.py`), en inglés y sin forma de
  traducirlo. `language="es"` no le afecta.
- La cabecera de `ui.date` la compone Quasar con un orden fijo (día de la semana, mes, día), sea cual sea
  el idioma.

## Goals / Non-Goals

**Goals:** cumplir RNF-10 en los dos sitios, con las piezas que ya existen.

**Non-Goals:** ver «Fuera de este cambio» en `proposal.md`.

## Decisions

### 1. Sustituir las dos páginas de error de NiceGUI por una propia

`contractmaker/ui/error_page.py`, registrada en `setup()` de `app.py`: con `app.exception_handler(404)`
para la dirección que no existe y con `app.on_page_exception` para una página que falla. Usa `PageHeader`
con su enlace de vuelta: no hace falta una pieza base nueva.

Comprobado el 24/12/2026 en un contenedor desechable, con la versión instalada: los dos registros
sustituyen a las páginas de la librería, con los códigos 404 y 500, y el texto del error no llega a la
página.

Alternativas: una ruta que recoja cualquier dirección, que competiría con los ficheros que sirve NiceGUI y
respondería 200; y sustituir `error_content`, un detalle interno de la librería.

El 404 de un recurso interno de NiceGUI también respondería con esta página en lugar de con la suya. Nadie
la lee.

### 2. Ocultar la cabecera del calendario

`ui.date` con la prop `minimal`. Es la opción que ya apuntaba `mediciones-rnf.md` en I0.

Alternativa: dejar la cabecera y escribir su texto («vie, 25 dic») con las props `title` y `subtitle`. Pide
recalcularlo en cada cambio de la fecha y repetir los nombres en castellano, para mostrar un dato que ya
está en el campo.

### 3. El calendario se prueba con un navegador real

La cabecera la pinta el navegador, así que `User` solo puede comprobar que está la prop. El test va en
`tests/browser` (ADR-0021: idioma y formatos en el navegador, y N-BUG-1).

### Cambios en la guía de interfaz (pendientes de aprobación)

- §2, detrás del punto del número que no existe: «Una dirección que no existe muestra "Esta página no
  existe.", y una página que falla, "No se ha podido mostrar la página", las dos con "← Encargos"
  (`ErrorPage`).»
- §4, en la tabla de componentes del dominio: `ErrorPage` | `ui/error_page.py` | dirección que no existe,
  página que falla.
- §5, «Fechas»: «El calendario no tiene cabecera (`minimal`): la de Quasar pone el mes antes del día.»

Ninguna decisión necesita un ADR: las dos se deshacen con poco y ninguna historia depende de ellas.

## Risks / Trade-offs

- [ADR-0021 pone un tope de 12 tests de navegador y ya hay 22] → este cambio añade uno. Revisar el tope es
  una decisión aparte, que no toma este cambio.
- [Una versión nueva de NiceGUI cambia cómo se sustituyen las páginas de error] → los tests de `tests/ui`
  fallan.
