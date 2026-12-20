# I1-T1 · Capa de tests con navegador real

**Estado:** pendiente
**Origen:** [I1 · Tests con navegador real](../README.md)
**Depende de:** — (ADR-0021 aceptado y fusionado)
**Cambio de OpenSpec:** `openspec/changes/i1-t1-browser-tests`
**Naturaleza:** Habilitador · **Capas:** Entorno
**Talla:** M. Lo difícil ya está probado en la prueba de concepto; lo nuevo es repartirlo
entre la imagen, dos scripts, la integración continua y la configuración de pytest sin
romper `./tests.sh`.
**Riesgo:** medio
**Nota de riesgo:** que `tests/browser` entre en `./tests.sh` (el `testpaths` actual lo
recogería y fallaría sin Playwright en la imagen de test); que el trabajo nuevo supere los
10 minutos de ADR-0011; y que algún test salga inestable en GitHub Actions, que no es el
contenedor local de la prueba de concepto.
**Definición de terminado:** proyecto + N-HAB-1, N-HAB-2 + C-ENT-1, C-ENT-2, C-ENT-3

## Qué

La capa de tests con navegador real que decide ADR-0021, con los 4 tests de la prueba de
concepto movidos a `tests/browser`, ejecutable con `./tests-browser.sh` en el equipo y en
la integración continua, sin cambiar `./tests.sh` ni la imagen de producción.

Desbloquea los tickets de E2 en adelante cuyos criterios solo un navegador comprueba: los
números con coma al escribirlos, el foco, el teclado y 1366 × 768 (C-UI-3, N-FUN-2).

## Terminado cuando

- [ ] `./tests-browser.sh` pasa en el equipo y en la integración continua con los 4 tests
  (ADR-0021).
- [ ] `./tests.sh` sigue en verde, con la cobertura del 100 %, sin ejecutar `tests/browser`
  y sin Playwright en su imagen (ADR-0021, C-ENT-1).
- [ ] La imagen de producción no lleva Playwright, y `tests.sh` lo comprueba como hace con
  el catálogo de estados (ADR-0017).
- [ ] El test del doble clic falla sin la corrección de AR-1, y el del teclado falla si la
  casilla pierde el foco (mutantes; ADR-0021).
- [ ] Se anota cuánto tardan la construcción y la ejecución en GitHub Actions
  (ADR-0021, ADR-0011).
- [ ] Se compara una vez con la imagen oficial de Playwright (tamaño, tiempo y si trae
  Python 3.14) y se anota el resultado; si no es claramente mejor, se queda la imagen
  propia (ADR-0021).
- [ ] La §1.4 del `README.md` y «Comandos» de `CLAUDE.md` dicen cómo se ejecutan estos
  tests (C-ENT-3).
- [ ] *(De la persona, a mano)* decidir si el trabajo nuevo se exige en las reglas de la
  rama `main` de GitHub.

## Revisión adversarial

Sí, sobre los commits del ticket: no entrega funcionalidad, pero tiene código de entorno
que puede romper la integración continua, y sus tests se prueban con mutantes.
