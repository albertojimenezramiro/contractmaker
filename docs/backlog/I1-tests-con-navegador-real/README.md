# I1 · Tests con navegador real (habilitador)

**Habilitador técnico:** no es una épica ni aporta funcionalidad al diseñador. No tiene
historias de usuario: se divide directamente en tickets técnicos, que pasan a OpenSpec
como los de las épicas y los de [I0](../I0-esqueleto-andante/README.md).

**Resultado:** la integración continua y el equipo pueden ejecutar una capa pequeña de
tests con un navegador real, para lo que el fixture `User` no puede observar (ADR-0021).
**Depende de:** I0
**Terminada cuando:** está construido lo de «Qué se construye» y se cumplen las
comprobaciones de «Qué se comprueba». El plazo de D-17 es antes de E2, que es donde
aparecen los números con coma al escribirlos.

## Qué se construye

| Pieza | ADR |
|---|---|
| Etapa `browser` del `Dockerfile`, con Playwright de versión exacta y su Chromium; la imagen de producción no cambia | ADR-0021, ADR-0017 |
| `tests-browser.sh` y un segundo trabajo de la integración continua que lo ejecuta; `./tests.sh` no ejecuta esta capa | ADR-0021, ADR-0011 |
| `tests/browser`, con los 4 tests de la prueba de concepto (rama `poc/e2e-playwright`) y el de la fixture de la consola | ADR-0021 |

## Qué se comprueba

| Comprobación | ADR | RNF |
|---|---|---|
| Un doble clic en «Quitar» solo quita un entregable (AR-1 de E1-H4.T5) | ADR-0021 | — |
| Ninguna pantalla tiene desplazamiento horizontal a 1366 × 768 | ADR-0021 | RNF-9 |
| Con el navegador en inglés, `05/02/2027` es el 5 de febrero | ADR-0021 | RNF-10 |
| Una casilla de documentación se marca con el teclado y no pierde el foco | ADR-0021 | — |
| La integración continua con el trabajo nuevo tarda menos de 10 minutos (el umbral de ADR-0011) | ADR-0011 | — |

Lo que no entra en esta capa lo dice ADR-0021: las reglas de negocio y sus límites, los
cálculos, lo que `User` ya prueba bien y el aspecto del PDF.

## Tickets

| Ticket | Depende de |
|---|---|
| [I1-T1 · Capa de tests con navegador real](tickets/I1-T1-capa-de-tests-con-navegador-real.md) | — |
