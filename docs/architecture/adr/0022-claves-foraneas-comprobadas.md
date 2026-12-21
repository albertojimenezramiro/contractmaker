# ADR-0022 · Claves foráneas comprobadas, con los hijos borrados antes que sus padres

**Fecha:** 21/12/2026 · **Estado:** Aceptado · **Decisión:** D-18 · **Nivel:** Transversal

## Contexto

ADR-0016 guarda cada encargo entero en una transacción: borra lo que cuelga de él y lo
vuelve a escribir. Las tablas declaran sus referencias (`deliverables` a `jobs`,
`required_documents` a `jobs`), pero SQLite no las comprueba, porque `PRAGMA foreign_keys`
está desactivado por defecto. La revisión adversarial de E1-H4.T2 (AR-2, 20/12/2026) lo
aplazó a E2: las horas de cada orden (E2-H1) apuntarán al `id` de su entregable, que cambia
en cada guardado y se reutiliza, y unas horas que no se borraran antes podrían quedar en
otro entregable sin ningún error. Activar la comprobación fija una regla para cada tabla
que añadan las historias siguientes, así que se decide aquí y no en el diseño de una
historia.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de abril de 2027;
F-2 — semilla de un producto real; F-16 — clases con responsabilidades separadas; F-5 —
que se pueda probar bien; F-10 — no se pierde nada confirmado (RNF-7); F-11 — 1 segundo o
menos para recalcular (RNF-5); F-12 — escala pequeña.
Decisiones previas que limitan: ADR-0016 — SQLite con `sqlite3` detrás de un repositorio,
el encargo entero en una transacción, esquema versionado; ADR-0018 — un fallo de escritura
llega a la interfaz como `JobNotSavedError`; ADR-0003 — el dominio no depende de la
persistencia.
Condiciones que debe respetar: ninguna.

## Opciones consideradas

### A. Activarla, con comprobación inmediata y los hijos borrados antes que sus padres

- **A favor:** F-10 y F-5, un guardado que se deje filas hijas falla en el acto con un
  error claro y la transacción lo deshace todo: unas horas nunca acaban en otro entregable
  sin aviso; F-16, solo toca la persistencia; F-1, una línea al abrir la conexión y el
  orden de los borrados.
- **En contra:** F-2, cada tabla nueva obliga a borrar los hijos antes que el padre (un
  orden mal puesto da un error, nunca datos malos); F-11 y F-12, la comprobación cuesta
  algo, poco si las referencias tienen índice.

### B. No activarla: confiar en el orden del guardado y en los tests

- **A favor:** F-1, no hay nada que hacer; F-5, un test como «Quitar un entregable no
  mueve las horas de otro» pilla el fallo de AR-2 en el guardado de hoy.
- **En contra:** F-10 y F-2, solo protege donde hay un test: un borrado olvidado en una
  tabla de una historia futura pasaría sin aviso, y las referencias del esquema serían
  decorativas (sus mutantes sobreviven, AR-1 de E1-H4.T2).

### C. Activarla con `ON DELETE CASCADE`

- **A favor:** F-1, borrar los entregables arrastra sus líneas, y el guardado borra menos
  tablas a mano; encaja con borrar y volver a escribir el encargo entero.
- **En contra:** F-10 y F-5, el borrado se vuelve implícito: si una historia borrara un
  entregable fuera del guardado completo, sus horas desaparecerían sin aviso; F-2, el SQL
  del guardado no muestra todo lo que borra.

Se descarta la comprobación diferida (`PRAGMA defer_foreign_keys` en cada transacción):
quitaría el orden de los borrados, pero hay que activarla en cada transacción, y la
documentación avisa de que desactivarla mal deja pasar violaciones.

## Decisión

A: la conexión activa `PRAGMA foreign_keys` al abrirse, con comprobación inmediata, y
cada guardado borra los hijos antes que sus padres. El motivo principal son F-10 con F-5:
el fallo que preocupa, unas horas en el entregable equivocado, es silencioso, y A lo
convierte en un error que se ve, a cambio de una línea y del orden de los borrados.

Cómo se aplica:

- **Activación:** al abrir la conexión, antes de migrar. Dentro de una transacción el
  pragma no hace nada, y no avisa.
- **Orden:** al guardar, se borran primero los hijos y se escriben primero los padres. No
  se usa `ON DELETE CASCADE`.
- **Índices:** cada referencia que no cubra una clave primaria o un índice existente lleva
  el suyo, para que comprobarla no recorra la tabla hija entera. En E2-H1,
  `estimate_lines (contract_number, code)`.
- **Una violación es un error de programación:** llega como `sqlite3.IntegrityError`, que
  el repositorio no convierte en `JobNotSavedError` (ADR-0018). La transacción se deshace
  y queda lo último guardado.
- **Migraciones:** el test de cada migración que añade o cambia una referencia comprueba
  que `PRAGMA foreign_key_check` no da nada sobre una base de datos de la versión
  anterior.

## Consecuencias

- **Buenas:** las referencias del esquema se cumplen y tienen test; un guardado que deja
  filas huérfanas falla en lugar de corromper otros datos; no cambia nada fuera de la
  persistencia.
- **Malas:**
  - cada tabla nueva que cuelga de otra exige el orden de borrado y, si hace falta, un
    índice;
  - cada escritura comprueba las referencias, un coste pequeño a la escala de F-12;
  - activar la comprobación no revisa las filas que ya existen: lo cubre el test de cada
    migración con `foreign_key_check`;
  - el modo de demostración y los tests usan la misma conexión, así que también comprueban
    (es lo que se quiere).
- **Sobre las decisiones aplazadas:** D-11 queda abierta; el PDF solo lee encargos.

## Qué haría cambiar la decisión

- Que la medición de RNF-5 con un encargo de 10 entregables con 12 órdenes muestre que el
  guardado se acerca al segundo por la comprobación: primero se revisan los índices; si no
  basta, se pasa a B con un test por tabla.
- Que una historia necesite guardar un encargo por partes, en vez de entero (ADR-0016): se
  revisa si la cascada (C) tiene sentido en alguna tabla.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Última versión de SQLite: 3.55.0, del 07/12/2026; la imagen trae la 3.46.1 | https://www.sqlite.org/index.html; ejecución en la imagen | 21/12/2026 |
| La comprobación está desactivada por defecto y se activa en cada conexión | https://www.sqlite.org/foreignkeys.html | 21/12/2026 |
| `PRAGMA foreign_keys` no hace nada dentro de una transacción, sin dar error | https://www.sqlite.org/pragma.html, https://www.sqlite.org/foreignkeys.html | 21/12/2026 |
| La clave del padre tiene que ser su clave primaria o tener un `UNIQUE` con las mismas columnas, también si es compuesta | https://www.sqlite.org/foreignkeys.html | 21/12/2026 |
| El índice en las columnas del hijo no es obligatorio, pero sin él cada borrado del padre recorre la tabla hija entera | https://www.sqlite.org/foreignkeys.html | 21/12/2026 |
| `ON DELETE CASCADE` borra las filas hijas; la comprobación diferida espera al `COMMIT`, y `defer_foreign_keys` se apaga en cada `COMMIT` o `ROLLBACK` | https://www.sqlite.org/foreignkeys.html, https://www.sqlite.org/pragma.html | 21/12/2026 |
| `PRAGMA foreign_key_check` da una fila por cada violación | https://www.sqlite.org/pragma.html | 21/12/2026 |
| En la imagen, con `autocommit=True`: `foreign_keys` es 0 al abrir, sigue en 0 si se activa dentro de `BEGIN` y pasa a 1 fuera; una fila hija sin padre da `IntegrityError` con `SQLITE_CONSTRAINT_FOREIGNKEY` | ejecución en `contractmaker:test`, SQLite 3.46.1 | 21/12/2026 |

- **No comprobado:** que activar la comprobación no revise las filas ya existentes es una
  deducción; la documentación no lo dice explícitamente. Por eso cada migración lo
  comprueba con `foreign_key_check`. El coste en el guardado se mide con RNF-5 (tarea 4.6
  de E2-H1).
