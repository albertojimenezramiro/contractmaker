# Tasks

Cada tarea es un commit (Conventional Commits en inglés, con el id del ticket como ámbito) que deja `./tests.sh`
en verde. Los tests se escriben antes que el código y se ve que fallan. Cada grupo es un ticket, en el orden de
implementación de la historia, que va en la rama `e4/e4-h1-price-urgent-job`. Las tareas de verificación no
producen commit salvo que cambien ficheros.

Los grupos 1 y 2 se pueden implementar ya. El grupo 3 no empieza hasta que E5-H1 esté en `main`.

## 1. E4-H1.T1 · El encargo urgente, con su recargo y sin plazo de cambios

- [x] 1.1 Añadir a `calculation.py` `rush_surcharge(subtotal)`, el 50 % redondeado (design, decisión 1). Tests en
  `tests/domain/test_calculation.py` con 370,40 €, 363,40 €, 99,77 € y 0,00 €. Se verifica con esos tests en verde.
- [x] 1.2 Hacer que `set_hours` solo acepte unas horas si el encargo se puede calcular con urgencia y sin ella, con
  la función privada que calcula el total (design, decisión 2), y bajar las horas de los tests de
  `tests/domain/test_job.py` y `tests/ui/test_job_page.py` que ya no caben. Tests con los scenarios de `estimates`
  «Unas horas con las que dos entregables no caben juntos no cambian la orden» y «Unas horas que solo caben si el
  encargo no es urgente no cambian la orden», y uno de dominio con un importe que con el recargo sale exacto y sin él
  no. Se verifica con esos tests en verde.
- [x] 1.3 Añadir a `Job` `is_rush`, `set_rush()` y `rush_surcharge()`, y contar el recargo en `vat()` y `total()` y la
  urgencia en `revision_days()` (design, decisión 1). Tests en `tests/domain/test_job.py` con los scenarios de
  `calculations` del recargo, del IVA, del importe total y del plazo de cambios de un encargo urgente; las cifras de
  CA-5; que un encargo nuevo no es urgente; que con «PDF generado» la marca se rechaza y no cambia; y que se conserva
  al volver a ponerlo en preparación. Se verifica con esos tests en verde.
- [x] 1.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DOM-1, C-DOM-2 y C-DOM-3.
  - Las comprobaciones de `./tests.sh`, en verde (24/12/2026): 1174 tests, lint, formato y prueba de humo, con los tests
    repartidos en contenedores simultáneos.
  - La verificación del grupo no encontró nada crítico: un `import` partido sin necesidad (`ca2fdf0`).
  - DoD: P-2 a P-6 y C-DOM-1 a C-DOM-3 cumplen. N-FUN-1 no tiene criterios que mirar, porque el ticket no cierra ninguno.
    N-FUN-2 se hace al terminar la historia (tarea 4.4). P-1 se mira en la integración continua tras el push. La
    revisión adversarial está en `reports/2026-12-24-adversarial-review-E4-H1.T1.md`.
  - En la 1.2, el test de las horas que solo caben si el encargo es urgente nació en verde; se vio fallar con un cambio
    temporal.

## 2. E4-H1.T2 · Guardar la marca de urgente

- [x] 2.1 Añadir la migración 7, con la columna `is_rush` (design, decisión 3), y pasar a 7 la versión que esperan los
  tests. Test en `tests/integration/test_migrations.py` con el scenario «Base de datos anterior a la urgencia»
  (`job-storage`), con su copia previa. Se verifica con ese test en verde y con que el repositorio sigue guardando y
  leyendo encargos.
- [x] 2.2 Guardar y leer la marca en `SqliteJobRepository` y copiarla en `InMemoryJobRepository`. Tests en
  `tests/integration/test_job_repository.py`, con los dos repositorios, con el scenario «Marcar y desmarcar un encargo
  ya guardado se conserva» (`job-storage`), al abrirlo y al listar y, en SQLite, con un repositorio nuevo; y un
  encargo que ya es urgente al crearlo. Se verifica con esos tests en verde.
- [x] 2.3 Test en `tests/integration/test_durability.py` con el scenario «Cierre forzado después de marcar la
  urgencia» (`job-storage`), que comprueba también el total de 672,28 € al volver a abrir (CA-11). Se verifica con ese
  test en verde.
- [x] 2.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 (al terminar la historia), C-DAT-1 y C-DAT-2.
  - `./tests.sh`, en verde (25/12/2026): 1187 tests, lint, formato y prueba de humo.
  - La verificación del grupo no encontró nada que arreglar.
  - DoD: P-2 a P-6, C-DAT-1 y C-DAT-2 cumplen. N-FUN-1 no tiene criterios que mirar, porque el ticket no cierra ninguno.
    N-FUN-2 se hace al terminar la historia (tarea 4.4). P-1 se mira en la integración continua tras el push. La
    revisión adversarial está en `reports/2026-12-25-adversarial-review-E4-H1.T2.md`.
  - En la 2.3, el test del cierre forzado nació en verde; se vio fallar con un cambio temporal.

## 3. E4-H1.T3 · Marcar un encargo como urgente en su página

- [x] 3.1 Comprobar que E5-H1 está en `main` y traer `main` a la rama con un merge; si no lo está, parar. Se verifica
  con `./tests.sh` en verde después del merge y con `openspec validate e4-h1-price-urgent-job --strict`.
- [x] 3.2 Mostrar en `JobAmounts` la línea «Recargo por urgencia (50 %)» de un encargo urgente, que `refresh()` muestra
  u oculta sin repintar (design, decisión 5), con los estados «urgente» y «urgente sin horas» en el docstring, el
  catálogo y la tabla de la guía. Tests en `tests/ui/test_job_amounts.py` con los scenarios de `estimates` «El precio
  de un encargo urgente lleva la línea del recargo» y «El recargo solo se lee», el recargo a 0,00 €, y que sin urgencia
  la línea no se ve. Se verifica con esos tests en verde.
- [x] 3.3 Añadir `RushMark` y ponerlo en `JobPage` encima de los importes (design, decisión 4), con sus estados en el
  docstring y en el catálogo. Con «PDF generado» nace ya en solo lectura: el test de `tests/browser` que recorre un encargo
  con PDF exige que el teclado no llegue a ninguna casilla. En la guía de interfaz: el patrón de la decisión 4, con su texto ya aprobado, y
  `RushMark` en la tabla de componentes. Tests en `tests/ui` con los scenarios de `estimates` de marcar y desmarcar, del
  medio céntimo, de cambiar unas horas de un encargo urgente, del encargo sin horas y de los plazos; y con los de `jobs`
  «Un encargo recién creado no es urgente», «Un encargo anterior a la urgencia no es urgente», «Desmarcar también se
  conserva» y «La lista muestra el total de un encargo urgente». Se verifica con esos tests y `./tests-browser.sh` en verde.
- [x] 3.4 Tests en `tests/ui/test_job_page.py` con los scenarios de `jobs` «Si no se puede guardar la urgencia, se
  avisa» y «La urgencia guarda lo pendiente», y con el de `estimates` «La urgencia se aplica en 1 segundo o menos en un
  encargo grande», que comprueba que todo se pone al día. Se verifica con esos tests en verde.
- [x] 3.5 En `tests/browser`: marcar y desmarcar la urgencia con la barra espaciadora conserva el foco en la casilla, y
  la página de un encargo urgente no tiene desplazamiento horizontal a 1366 × 768 (RNF-9, C-UI-3, ADR-0021). Se verifica
  con `./tests-browser.sh` en verde.
- [x] 3.6 Añadir al README de E4, con la aprobación del usuario, la nota de que, hasta E4-H2, el contrato de un encargo
  urgente sale sin la línea del recargo, con un plazo de cambios de 0 días y sin la cláusula «Urgencias», y no se envían
  contratos urgentes reales (condición propia). Se verifica con la nota en el fichero.
- [x] 3.7 Medir RNF-5 con un encargo de 10 entregables con 12 órdenes: desde que se pulsa la casilla hasta que se ven los
  importes y los plazos nuevos, al marcar y al desmarcar, en Chrome, y anotarlo en `docs/prd/mediciones-rnf.md`. Se
  verifica con 1 segundo o menos las dos veces; si no cumple, se para.
- [x] 3.8 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6 y las dos condiciones propias (el patrón en la guía
  y la nota del README). A mano, con `./start.sh` y Chrome a 1366 × 768: CA-1 a CA-12; con `./components.sh`, los estados
  de `RushMark` y los nuevos de `JobAmounts`.
  - `./tests.sh` (1384 tests, lint, formato y prueba de humo) y `./tests-browser.sh` (28 tests), en verde (25/12/2026).
  - A mano (25/12/2026), la herramienta de `bc0f557` arrancada con `./start.sh`, configuración de ejemplo, Google
    Chrome 156 sin interfaz a 1366 × 768, manejado por el agente: CA-1 a CA-12 cumplen, con las cifras de los
    criterios. CA-10, con una base de datos dejada en la versión 6, que se migra con su copia previa, y con un encargo
    nuevo; CA-11, matando el contenedor; CA-12, quitando el permiso de escritura al directorio de datos. Sin
    desplazamiento horizontal en ninguna pantalla recorrida.
  - Con `./components.sh`, los tres estados de `RushMark` y «urgente» y «urgente sin horas» de `JobAmounts`: la lista de
    la guía (§7) cumple.
  - DoD: P-2 a P-6, N-FUN-1, N-FUN-2, C-UI-1 a C-UI-6 y las dos condiciones propias cumplen. P-1 se mira en la
    integración continua tras el push. La revisión adversarial está en
    `reports/2026-12-25-adversarial-review-E4-H1.T3.md`.
  - En la 3.4 y la 3.5 los tests nacieron en verde. Los de la 3.4 se vieron fallar quitando el guardado de la casilla,
    como cambio temporal; los de la 3.5 no se han visto fallar.

## 4. E4-H1.T4 · La marca con dos ventanas y con el PDF generado

- [x] 4.1 Poner al día la casilla de una ventana atrasada con `RushMark.refresh()`, apuntado en `JobSaver.on_save`, sin que
  cuente como una pulsación (design, decisión 4). Tests en `tests/ui/test_job_page.py`, con dos ventanas, con los
  scenarios de `jobs` «Un cambio de horas en una ventana atrasada conserva la marca», leyendo después con un repositorio
  nuevo, y «Marcar lo que ya se marcó en otra ventana», y con el de `estimates` «Al salir de un campo sin tocarlo, se ve
  la urgencia marcada en otra pestaña»; y que ponerse al día no guarda otra vez. Se verifica con esos tests en verde.
- [x] 4.2 Test en `tests/ui` con el scenario de `jobs` «Con “PDF generado”, la marca se ve, pero no se cambia», y un encargo
  urgente en el test de `tests/browser` que comprueba que ni el ratón ni el teclado cambian un encargo con PDF. Nacen en
  verde, porque la solo lectura viene de la tarea 3.3: cada uno se ve fallar con un cambio temporal que no se confirma. Se
  verifica con `./tests.sh` y `./tests-browser.sh` en verde.
- [x] 4.3 Tests en `tests/ui/test_job_page.py` con los scenarios de `jobs` «Otra ventana abierta tampoco puede cambiar la
  marca», que comprueba la casilla, el aviso y lo guardado, y «De vuelta en preparación, la marca se conserva y se puede
  cambiar», con el botón de E5-H1. Nacen en verde: cada uno se ve fallar con un cambio temporal que no se confirma. Se
  verifica con esos tests en verde.
- [x] 4.4 Verificar DoD P-1 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6. A mano, con `./start.sh` y Chrome a 1366 × 768:
  CA-13 a CA-16; con `./components.sh`, «solo lectura» de `RushMark`; y, al terminar la historia, N-FUN-2 de E4-H1.T1 y
  E4-H1.T2.
  - `./tests.sh` (1390 tests, lint, formato y prueba de humo) y `./tests-browser.sh` (28 tests), en verde (25/12/2026).
  - A mano (25/12/2026), la herramienta de `32d8e4e` arrancada con `./start.sh`, configuración de ejemplo, Google
    Chrome 156 sin interfaz a 1366 × 768, manejado por el agente: CA-13 a CA-16 cumplen, con las cifras de los
    criterios. Sin desplazamiento horizontal en las ventanas recorridas.
  - Con `./components.sh`, «solo lectura» de `RushMark`: la lista de la guía (§7) cumple.
  - N-FUN-2 de E4-H1.T1 y E4-H1.T2: no cierran ningún criterio; los criterios a los que contribuyen se han recorrido
    al cerrarlos E4-H1.T3 y este ticket.
  - DoD: P-2, P-4 a P-6, N-FUN-1, N-FUN-2 y C-UI-1 a C-UI-6 cumplen. P-1 se mira en la integración continua tras el
    push. La revisión adversarial está en `reports/2026-12-25-adversarial-review-E4-H1.T4.md`.
  - En la 4.2 y la 4.3 los tests nacieron en verde; cada uno se vio fallar con un cambio temporal (la casilla sin solo
    lectura, `set_rush` sin comprobar el bloqueo y `reopen` quitando la marca). El de la 4.1 «Marcar lo que ya se marcó
    en otra ventana» también nació en verde y no se ha visto fallar.

## Workflow follow-up

- En cada ticket, tras su grupo: `/openspec-verify-change`, `/adversarial-review` y el push de la rama.
- En el último ticket (E4-H1.T4), `/openspec-archive-change` y el pull request de la historia, después de que E5-H1 esté
  archivada en `main`.
