# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja `./tests.sh` en
verde. Los tests se escriben antes que el código y se ve que fallan. La historia tiene un solo ticket y va en la rama
`e4/e4-h2-urgent-contract`, que sale de E4-H1.T1 terminado, con `main` traído con un merge.

Las tareas 1.1 a 1.3 se pueden implementar ya. La 1.4 no empieza hasta que E4-H1 esté en `main`.

## 1. E4-H2.T1 · Las condiciones de urgencia en el contrato

- [x] 1.1 Añadir `rush_surcharge` a `QuoteSummary` y rellenarlo en `Job` (design, decisión 1), y mostrar en la tabla del
  presupuesto la fila «Recargo por urgencia (50 %)» y no la de «Plazo de cambios» si el encargo es urgente (decisión 2). Tests en
  `tests/domain/test_contract.py`: el recargo del encargo de referencia urgente, con su IVA, su total y sus pagos; `None` si no
  es urgente; y 0,00 € con todas sus órdenes a 0 €/h. En `tests/integration/test_contract_pdf.py`: la tabla entera del contrato
  urgente, el recargo de 0,00 € con su fila, y que un contrato urgente al que le falta un dato que escribe no se compone. Se
  verifica con esos tests en verde y con que la tabla del que no es urgente no cambia.
- [x] 1.2 Poner en la plantilla la cláusula «Urgencias» y quitar el párrafo del plazo de cambios si el encargo es urgente
  (decisión 2). Tests en `tests/integration/test_contract_pdf.py` (decisión 3): el texto entero contra el `.odt`, con el
  contrato urgente y con el que no lo es; las diferencias entre los dos son solo las de CA-5; los importes de las condiciones
  particulares son los de la tabla; y la cláusula sale también con el recargo a 0,00 €. Se verifica con esos tests en verde.
- [x] 1.3 Pasar los tests de maquetación también con contratos urgentes: el que hace todas las comprobaciones, de 1 a 10
  entregables, y el que mueve los saltos de página, con 1 y con 10. Nacen en verde: se ven fallar con un cambio temporal del CSS
  que no se confirma. Se verifica con esos tests en verde.
- [x] 1.4 Comprobar que E4-H1 está en `main`, con su cambio archivado, y traer `main` a la rama con un merge; si no lo está,
  parar. Se verifica con `./tests.sh` y `./tests-browser.sh` en verde después del merge y con
  `openspec validate e4-h2-urgent-contract --strict`.
- [x] 1.5 Tests en `tests/ui` que marcan la casilla «Urgente» en la página y generan el contrato: en
  `test_contract_generation.py`, CA-1 a CA-4, con la tabla y las condiciones particulares; en `test_contract_correction.py`,
  CA-7 entero, desde el contrato urgente hasta el que ya no lo es. Nacen en verde: cada uno se ve fallar con un cambio temporal
  que no se confirma. Se verifica con esos tests en verde.
- [x] 1.6 Quitar del README de E4 la nota sobre el contrato urgente incompleto (condición propia). Se verifica con que el README
  ya no la tiene.
- [x] 1.7 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DOM-1 a C-DOM-3, C-CON-1 a C-CON-3 y la condición propia. A mano, con
  `./start.sh` y Chrome: CA-1 a CA-7, marcando la urgencia en la página y abriendo los PDF; en CA-6, con 1, 5 y 10 entregables.
  - `./tests.sh`: 1436 en verde (25/12/2026), con las pruebas de humo y las comprobaciones de la imagen.
  - `./tests-browser.sh`: 28 en verde (25/12/2026).
  - A mano, sobre `07a4a57` (después solo cambian tests y documentos): `./start.sh` con la configuración de ejemplo
    sobre datos temporales, y Google Chrome 156 sin ventana, manejado por el agente, a 1366 × 768. CA-1 a CA-5 y CA-7
    cumplen, mirados con el texto de los PDF y su diferencia entre el urgente y el que no lo es. CA-6 cumple con 1, 5
    y 10 entregables, con notas, cliente y proyecto largos: nada fuera de los márgenes, ningún título solo, y el
    presupuesto y la «Conformidad» enteros.
  - DoD: P-2 a P-6, N-FUN-1, N-FUN-2, C-DOM-1 a C-DOM-3, C-CON-1 a C-CON-3 y la condición propia cumplen. P-1 se mira
    en la integración continua tras el push. La revisión adversarial está en
    `reports/2026-12-25-adversarial-review-E4-H2.T1.md`.
  - Nacieron en verde y se vieron fallar con un cambio temporal: el test de los importes de las condiciones
    particulares (1.2), los de maquetación con contratos urgentes (1.3) y los de `tests/ui` (1.5).

## Workflow follow-up

- Si la implementación para en la tarea 1.4, se hace el push de lo hecho hasta la 1.3, para que la integración continua lo
  compruebe. El ticket sigue abierto.
- Tras el grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- `/openspec-archive-change` y el pull request de la historia.
