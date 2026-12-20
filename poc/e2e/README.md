# PoC · Tests con navegador real (Playwright)

Prueba acotada del 21/12/2026 para decidir si merece la pena una capa de tests con
navegador real (opción B del [ADR-0010](../../docs/architecture/adr/0010-tests-en-tres-niveles-sin-navegador.md)),
esta vez con Playwright y no con el `Screen` de NiceGUI. No toca `contractmaker/`, `tests/`,
`Dockerfile` ni `tests.sh`.

## Qué hay

- `Dockerfile`: la imagen de tests más Playwright 1.66.1 y su Chromium.
- `serve.py`: arranca la aplicación real en un puerto libre.
- `conftest.py`: un proceso de la aplicación por test, con su directorio de datos; un
  Chromium de 1366 × 768 con el idioma del navegador elegible; y un fallo al terminar si la
  consola del navegador tuvo errores.
- `test_browser.py`: cuatro tests de lo que el fixture `User` no puede ver.

## Cómo se ejecuta

```sh
docker build --file poc/e2e/Dockerfile --tag contractmaker:e2e .
docker run --rm -v "$PWD/poc/e2e:/app/poc/e2e:ro" contractmaker:e2e \
    pytest poc/e2e -o addopts="" --import-mode=importlib -p no:cacheprovider -q
```

## Resultados

| Qué se midió | Resultado |
|---|---|
| Tests | 4: doble clic en «Quitar» (AR-1 de E1-H4.T5), sin desplazamiento horizontal a 1366 × 768 (RNF-9), fecha `05/02/2027` con el navegador en `en-US` (RNF-10) y casilla con el teclado sin perder el foco (RF-12) |
| Estabilidad | 20 ejecuciones de la suite, en 4 contenedores a la vez: 20 en verde |
| Tiempo | Unos 10 s la suite sola; 13-14 s con 4 contenedores a la vez |
| Imagen | 1,53 GB, frente a los 253 MB de la imagen de tests. Primera construcción: 2 min 20 s |
| El doble clic sin la corrección de AR-1 | Falla: quedan 4 entregables y no 5. El test de `User` del proyecto también falla, porque comprueba el filtro del botón y no el efecto |
| Mutante: línea ancha en la página del encargo | El test de desplazamiento falla (`scrollWidth 2816 > clientWidth 1366`) |
| Mutante: día y mes intercambiados al leer la fecha | El test del navegador en inglés falla (`2027-05-02 != 2027-02-05`) |

## Lo que se encontró al montarlo

- La imagen `python:3.14-slim` no trae `libatomic1`, que necesita el Node de Playwright.
- NiceGUI toma la aplicación por uno de sus tests de pantalla si el proceso hereda
  `PYTEST_CURRENT_TEST`; el arranque lo quita.
- La aplicación acepta el puerto solo por `main.py` (8080 fijo), así que `serve.py` lo
  arranca aparte con `ui.run`.

## Lo que no se midió

- El test del teclado no tiene mutante.
- Chromium de Playwright, no el Google Chrome 156 de las comprobaciones manuales.
- El tiempo en GitHub Actions, ni cómo entraría en `./tests.sh` (C-ENT-1).
- Firefox y WebKit.
- Una suite con muchos más tests: 20 ejecuciones de 4 no bastan para hablar de estabilidad
  a largo plazo.
- Playwright 1.66.1 y NiceGUI 4.1.0 son las versiones de hoy; no se ha mirado la
  documentación de NiceGUI sobre Playwright, solo se ha probado que funciona.
