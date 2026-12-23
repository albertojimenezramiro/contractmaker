# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja
`./tests.sh` en verde. Los tests se escriben antes que el código y se ve que fallan. La historia
tiene un solo ticket y va en la rama `e3/e3-h2-price-breakdown`, que sale de
`e3/e3-h1-generate-contract`. Lo que falta de E3-H1 y de `main` (con los tickets de esta historia en
el backlog) se trae con un merge, nunca con un rebase de esta rama una vez subida.

## 1. E3-H2.T1 · El presupuesto en el contrato

- [ ] 1.1 Añadir `QuoteLine` y `QuoteSummary` a `domain/contract.py`, pasar a `QuoteSummary` el total,
  los pagos y los plazos de `Contract`, rellenarlo en `Job.contract` y leerlos de ahí en las
  condiciones particulares (decisión 1). Añadir `QuoteLine` a «Presupuesto simplificado» en el
  glosario, con la aprobación del usuario. Tests en `tests/domain/test_contract.py` (RF-28, RF-17): las
  líneas del encargo de referencia, en su orden, con el nombre corto y no la descripción; el subtotal
  es la suma de las líneas; un entregable de 0 €; el anticipo y el último pago distintos. El test del
  dato que falta recorre también los campos del presupuesto. Se verifica con `./tests.sh` en verde.
- [ ] 1.2 Añadir la tabla a la plantilla y su CSS (decisiones 2 y 3). Tests en
  `tests/integration/test_contract_pdf.py` (RF-28, RNF-4, RNF-10; decisión 4): todas las filas de la
  tabla, comparadas enteras, con CA-1, CA-2, CA-3 y CA-6; una nota con caracteres especiales sale tal
  como se escribió; nada de la estimación en el HTML (CA-4); el presupuesto, en una página con 1 a 10
  entregables, con notas normales, en mayúsculas y de 140 «W», y cada importe en una línea (CA-7), con
  su control a 12 pt; los tests de maquetación de E3-H1, con las líneas del presupuesto. Se verifica
  con `./tests.sh` en verde.
- [ ] 1.3 Test en `tests/integration` de CA-5 (RF-33, RF-39): un encargo guardado con un catálogo se lee
  con un repositorio nuevo y el nombre corto cambiado en el fichero, se le añade otro entregable de ese
  tipo, y el presupuesto muestra los dos nombres. Se verifica con `./tests.sh` en verde.
- [ ] 1.4 Con E3-H1.T5 traído con un merge, tests en `tests/ui` que generan el contrato desde la página
  (RF-28, RF-33): CA-1 a CA-6, comparando las filas de la tabla del contrato que se ha generado; en
  CA-5, con la herramienta reiniciada sobre los mismos datos. Se verifica con `./tests.sh` en verde.
- [ ] 1.5 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-DOM-1, C-DOM-2, C-DOM-3, C-CON-1, C-CON-2,
  C-CON-3. A mano, con `./start.sh` y Chrome: CA-1 a CA-7, abriendo los PDF; en CA-7, con 1, 5 y 10
  entregables, y mirando que la tabla se lee bien a 9 pt.

## Workflow follow-up

- Tras el grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- `/openspec-archive-change` después de archivar `e3-h1-generate-contract`, que crea la capability
  `contracts`, y el pull request de la historia, que se fusiona después del de E3-H1.
