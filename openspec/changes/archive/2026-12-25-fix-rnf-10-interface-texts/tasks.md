# Tasks

## 1. Textos y formatos de la interfaz (Bug de RNF-10)

- [x] 1.1 Página propia para una dirección que no existe (`ErrorPage`, decisión 1), con sus dos estados del
  catálogo. Se verifica con un test de `tests/ui` de los dos scenarios de «Dirección que no existe», que
  falla sin la corrección.
- [x] 1.2 La misma página para una pantalla que falla al pintarse. Se verifica con un test de `tests/ui` del
  scenario de «Página que no se puede mostrar»: se ve el aviso, no el texto del error, que queda en el
  registro.
- [x] 1.3 Calendario sin cabecera (decisión 2). Se verifica con un test de `tests/browser`, con el navegador
  en inglés, que falla sin la corrección, y con `./tests-browser.sh` en verde.
- [x] 1.4 Llevar a `docs/interfaz.md` los tres cambios de `design.md`, ya aprobados, y quitar del README de
  E3 la nota del Bug. Se verifica leyendo el diff.
- [x] 1.5 Repetir la revisión de RNF-10 sobre lo que cambia, con `./start.sh` y Chrome en inglés, y anotar la
  fila en `docs/prd/mediciones-rnf.md`. Se verifica con la fila, aprobada por el usuario.
- [x] 1.6 Verificar DoD P-1 a P-6, N-BUG-1, N-BUG-2 y C-UI-1 a C-UI-6.
  - Comprobado el 25/12/2026, con `main` y E5-H1 traídas a la rama (`51da727`), 1327 tests con las mismas
    comprobaciones que `./tests.sh`, repartidos en varios contenedores, y 26 en `./tests-browser.sh`:
    - P-1: en verde en local; la integración continua se mira tras el push.
    - P-2: `tests/domain/test_test_citations.py` pasa.
    - P-3: una revisión adversarial, PASS; informe en `reports/2026-12-25-adversarial-review-fix-rnf-10.md`.
      Sus dos Minor están corregidos en `b2578d8` y `a9bf15b`.
    - P-4: cada tarea tiene su commit (1.1 `1b17ed9`, 1.2 `16ee7e6`, 1.3 `2b3806f`, 1.4 `3bf4ab6`, 1.5 `152cad1`
      y la 1.6 el de esta nota), sin ámbito porque el Bug no tiene ticket propio.
    - P-5: el diff no añade ninguna firma, IBAN ni email. P-6: sin términos nuevos del dominio.
    - N-BUG-1: sin `register_error_pages` fallan los 5 tests de `tests/ui/test_error_pages.py` que había
      entonces, y sin `minimal`, el del calendario; citan RNF-10.
    - N-BUG-2: `proposal.md` dice de dónde viene el fallo, y la nota del README de E3 está quitada.
    - C-UI-1 y C-UI-3: revisado con Chrome en inglés a 1366 × 768 (tarea 1.5), sin desplazamiento horizontal.
    - C-UI-2: `tests/ui/test_error_pages.py`. C-UI-4: el test de los colores pasa.
    - C-UI-5: `ErrorPage` lista sus dos estados, está en el catálogo y en la guía, y no añade piezas base.
    - C-UI-6: pasada sobre los dos estados de `ErrorPage` y los cuatro de `DateField` en el catálogo.
    - La verificación no encontró nada crítico; `70512fa` corrige un título de `design.md`.
