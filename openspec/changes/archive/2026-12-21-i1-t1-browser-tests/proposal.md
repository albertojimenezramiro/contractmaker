# Proposal

## Why

ADR-0021 decide una capa pequeña de tests con un navegador real para lo que el fixture
`User` de NiceGUI no puede observar: los eventos reales, la maquetación a 1366 × 768, el
idioma del navegador y los errores de consola. Nace de AR-1 de E1-H4.T5, un fallo que solo
se veía en Chrome, y de que cada historia repite a mano, sin conservarla, la misma pasada
con Chrome. Es el ticket I1-T1 del habilitador I1
(`docs/backlog/I1-tests-con-navegador-real/tickets/I1-T1-capa-de-tests-con-navegador-real.md`),
y el plazo de D-17 es antes de E2, donde aparecen los números con coma al escribirlos.

## What Changes

- Una etapa `browser` del `Dockerfile`, sobre la de `test`: `libatomic1`, Playwright de
  versión exacta (`requirements-browser.txt`) y su Chromium. La de producción sigue siendo
  la última y no cambia.
- `tests-browser.sh`: construye esa etapa y ejecuta `tests/browser` dentro del contenedor.
- `tests/browser`: las fixtures (la aplicación real en su propio proceso con datos
  temporales, y un Chromium de 1366 × 768 con el idioma a elegir, que hace fallar el test
  si la consola registra un error), un test que demuestra esa última fixture y los 4 tests
  de la prueba de concepto de la rama `poc/e2e-playwright` (doble clic en «Quitar»,
  desplazamiento horizontal, navegador en inglés, teclado).
- `pyproject.toml`: `--ignore=tests/browser` en `addopts`, para que `./tests.sh` no ejecute
  la capa.
- `tests.sh`: un paso más que comprueba que la imagen de producción no lleva Playwright ni
  su navegador.
- `ci.yml`: un segundo trabajo, independiente del primero, que ejecuta `./tests-browser.sh`.
- La §1.4 del `README.md` y «Comandos» de `CLAUDE.md` dicen cómo se ejecutan estos tests.
- No cambia nada de `contractmaker/` ni la imagen de producción, y `./tests.sh` conserva
  sus pasos y sus tests.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `quality-checks`: una capa de tests con navegador real que se ejecuta aparte de
  `tests.sh`, con la aplicación real y datos propios en cada test y con los errores de
  consola como fallo; la imagen de producción tampoco lleva Playwright; y la integración
  continua ejecuta también `tests-browser.sh`, en un trabajo aparte.

## Impact

- Ficheros: `Dockerfile`, `requirements-browser.txt` (nuevo), `tests-browser.sh` (nuevo),
  `tests/browser/` (nuevo), `pyproject.toml`, `tests.sh`, `.github/workflows/ci.yml`,
  `README.md` y `CLAUDE.md`.
- Dependencias: `playwright==1.66.1`, solo en la etapa `browser` (ADR-0021, C-ENT-2). La
  imagen de esa etapa pesa unos 1,5 GB, frente a los 253 MB de la de test.
- Integración continua: un trabajo más, que construye su imagen desde cero (ADR-0011).
- Decisiones: ADR-0021 (acepta esta capa), ADR-0010 y ADR-0011 (que modifica).
