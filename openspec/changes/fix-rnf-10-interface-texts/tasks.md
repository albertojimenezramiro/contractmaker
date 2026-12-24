# Tasks

## 1. Textos y formatos de la interfaz (Bug de RNF-10)

- [x] 1.1 Página propia para una dirección que no existe (`ErrorPage`, decisión 1), con sus dos estados del
  catálogo. Se verifica con un test de `tests/ui` de los dos scenarios de «Dirección que no existe», que
  falla sin la corrección.
- [ ] 1.2 La misma página para una pantalla que falla al pintarse. Se verifica con un test de `tests/ui` del
  scenario de «Página que no se puede mostrar»: se ve el aviso, no el texto del error, que queda en el
  registro.
- [ ] 1.3 Calendario sin cabecera (decisión 2). Se verifica con un test de `tests/browser`, con el navegador
  en inglés, que falla sin la corrección, y con `./tests-browser.sh` en verde.
- [ ] 1.4 Llevar a `docs/interfaz.md` los tres cambios de `design.md`, ya aprobados, y quitar del README de
  E3 la nota del Bug. Se verifica leyendo el diff.
- [ ] 1.5 Repetir la revisión de RNF-10 sobre lo que cambia, con `./start.sh` y Chrome en inglés, y anotar la
  fila en `docs/prd/mediciones-rnf.md`. Se verifica con la fila, aprobada por el usuario.
- [ ] 1.6 Verificar DoD P-1 a P-6, N-BUG-1, N-BUG-2 y C-UI-1 a C-UI-6.
