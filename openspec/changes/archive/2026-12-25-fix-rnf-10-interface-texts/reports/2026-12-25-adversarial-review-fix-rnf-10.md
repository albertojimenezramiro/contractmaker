# Revisión adversarial del Bug de RNF-10

- **Fecha:** 25/12/2026.
- **Veredicto:** PASS. Ningún Blocker ni Major; los dos Minor están corregidos.
- **Rango revisado:** `21febd2..152cad1`. Los mutantes y los tests de navegador se ejecutaron sobre `70512fa`,
  con el mismo código y los mismos tests: `152cad1` solo toca `mediciones-rnf.md` y `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 1326 tests, cobertura del 99 %, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 26 tests |
| La herramienta en un contenedor desechable, con peticiones HTTP | Las direcciones que no existen dan 404 con «Esta página no existe.»; con `list_jobs` fallando, `/` da 500 sin el texto ni la clase del error, que salen en el terminal |
| La misma prueba con el `app.py` de `21febd2` | Reproduce el defecto original |

## Hallazgos

### AR-1 (Minor, confirmado): una dirección que no existe no dejaba rastro en el registro

La página de NiceGUI escribía la dirección en el registro, y `_no_such_page`, que la sustituye, no. Si faltara
un recurso de la interfaz, la pantalla saldría rota sin que el terminal dijera qué dirección falló.

**Corregido** en `b2578d8`, con un test que falla sin el arreglo.

### AR-2 (Minor, confirmado): una nota de `mediciones-rnf.md` daba el defecto por pendiente

Debajo de la fila que da la interfaz por conforme, la nota de la cabecera del calendario seguía en presente y
proponía cómo arreglarla.

**Corregido** en `a9bf15b`, con el texto aprobado por el usuario.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Quitar `calendar.props("minimal")` | sí | Muerto |
| `language="es"` por `"en-US"` en `main.py` | sí | Muerto |
| Responder 200 en lugar de 404 | sí | Muerto |
| Quitar `app.on_page_exception(...)` | sí | Muerto |
| Título siempre `NO_SUCH_PAGE` | sí | Muerto |
| Quitar `WHAT_TO_DO` o `back=True` | no | Muerto (razonado): el test compara la lista exacta de textos |
| Mostrar el texto de la excepción en la página | no | Muerto (razonado): se comprueba en el HTML recibido |

## Descartados

- Si el usuario había aprobado la fila de la medición: la aprobó en la conversación, antes de `152cad1`.

## Lo que resistió

- Los cuatro scenarios tienen un test que comprueba su `THEN`.
- N-BUG-1: los tests de la página que falla y del calendario fallan sin su corrección, y el defecto del 404 se
  reproduce con el código anterior.
- Ni el mensaje ni la clase de la excepción llegan al navegador.
- La página de tiempo agotado de NiceGUI, también en inglés, solo se alcanza con páginas asíncronas, y las de
  la herramienta son síncronas.
- El cambio de `tests/browser/serve.py` no rompe los tests de la aplicación ni los del catálogo de estados.
- El filtro de `Host` no cambia, y el diff no añade ninguna firma, IBAN ni email.
