# Tasks

Cada tarea es un commit (Conventional Commits en inglés, ámbito `I0-T3`) que deja
`tests.sh` en verde. Este cambio no añade código del producto, así que no hay tests
nuevos.

## 1. Hoja de mediciones

- [x] 1.1 Crear `docs/prd/mediciones-rnf.md` con la introducción y los apartados de RNF-6,
  RNF-8 y RNF-10, todavía sin mediciones (ADR-0010).

## 2. Mediciones

- [x] 2.1 Crear la rama `poc/i0-t3-formatos` desde `main` con la página de la prueba de
  concepto, hacer la comprobación con Chrome en inglés y anotar en la hoja el resultado,
  con las capturas en `docs/prd/mediciones/rnf-10/` y el commit de la prueba de concepto
  (RNF-10).
- [x] 2.2 Cargar 500 encargos con el script de un solo uso, medir tres veces el tiempo
  hasta ver la lista completa y dónde se va, y anotarlo en la hoja (RNF-6).
- [ ] 2.3 Con la herramienta arrancada con `start.sh`, el diseñador intenta abrirla desde
  un móvil con datos móviles, por la IP pública y por la local; anotar el resultado en la
  hoja (RNF-8).

## 3. Cierre

- [ ] 3.1 Cerrar el ticket I0-T3: marcar los criterios con su evidencia, cambiar el
  criterio de RNF-10 para decir que se comprueba con la prueba de concepto y anotar que
  la revisión adversarial se salta porque el cambio no tiene código.
