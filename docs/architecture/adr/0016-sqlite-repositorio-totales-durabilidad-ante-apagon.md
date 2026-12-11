# ADR-0016 · SQLite con repositorio, instancia única, esquema versionado, totales calculados en el dominio y cambios que sobreviven a un apagón

**Fecha:** 11/12/2026 · **Estado:** Aceptado · **Decisión:** D-5 · **Nivel:** Fundacional
· **Reemplaza a:** ADR-0014

## Contexto

ADR-0014 decidió guardar los encargos en SQLite, con el módulo `sqlite3`, detrás de un
repositorio, con una sola instancia de cada encargo en el proceso, el bloqueo de RF-40
en el dominio, el esquema versionado y el importe total de la lista calculado por el
dominio. Para la durabilidad eligió el diario clásico con `synchronous=FULL`, porque
evita la corrupción ante un fallo o un corte de luz.

La revisión adversarial del código de I0-T2, del 10/12/2026 (AR-2 de su informe),
encontró que evitar la corrupción no basta para F-10: la documentación de SQLite
advierte que, con el diario clásico, `FULL` no es necesariamente duradero ante un corte
de luz, y que la última transacción confirmada puede deshacerse al reiniciar. RNF-7 pide
0 cambios confirmados perdidos también cuando se apaga el equipo. La prueba de cierre
forzado no lo detecta, porque la caché del sistema operativo sobrevive al proceso.

Este ADR repite la decisión de ADR-0014 y cambia solo la durabilidad.

Qué se guarda: por cada encargo, la cabecera (número, cliente, proyecto, fecha de
comienzo, estado, urgencia, plazos manuales y fecha del último PDF), sus entregables con
los textos copiados del catálogo, las órdenes de cada entregable con sus horas, la
descripción y la tarifa fijadas de cada orden en el encargo (RF-39, RF-16) y la
documentación elegida. Los catálogos y los datos del diseñador no se guardan aquí: se
leen de ficheros (ADR-0009). La escala es de 500 encargos y un usuario.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — clases con responsabilidades separadas; F-4 —
Docker en local, sin servicios externos; F-5 — que se pueda probar bien; F-7 — datos en
directorios del equipo; F-8 — céntimos exactos; F-10 — cada cambio se guarda solo y
sobrevive a un cierre forzado o un apagado (RNF-7); F-12 — escala pequeña (RNF-6: lista
de 500 encargos en 2 segundos o menos).
Decisiones previas que limitan: ADR-0001 — imagen Docker local, sin servicios externos;
ADR-0003 — un solo proceso, y el dominio no depende del mecanismo de persistencia;
ADR-0004 — Python 3.14 con NiceGUI, que construye una vista por pestaña; ADR-0015 — la
base de datos es un fichero en el directorio de datos; ADR-0009 — catálogos y datos del
diseñador en TOML; ADR-0012 — horas, tarifas e importes en `Decimal`, horas y tarifas
como texto en SQLite, y un solo módulo de cálculo en el dominio.
Condiciones que debe respetar: D-6 — directorios montados desde el equipo, locales y no
de red; D-11 — que siga abierta.

## Opciones consideradas

### Dónde y cómo se guarda (las de ADR-0006)

Se descarta de entrada SQLModel: sus modelos son a la vez modelo de datos y de base de
datos, lo que mete la persistencia en el dominio, contra ADR-0003.

- **SQLite con `sqlite3`, detrás de un repositorio escrito a mano.** A favor: F-10,
  transacciones atómicas y duraderas; F-16, el dominio no sabe nada de la base de datos;
  F-1, pocas tablas y SQL sencillo; F-4, sin paquetes añadidos; F-2, consultas entre
  encargos y un esquema que crece. En contra: la traducción entre objetos y filas y las
  migraciones se escriben a mano.
- **SQLite con SQLAlchemy 2.1.9 y Alembic 1.20.1.** A favor: F-2, escala mejor con
  muchas entidades. En contra: F-16, el mapeo natural va dentro de las clases, y mapear
  dataclasses existentes es «Legacy Feature»; F-1, curva de aprendizaje.
- **Un fichero JSON por encargo, con reemplazo atómico.** A favor: F-1, el menos código.
  En contra: F-10, la durabilidad depende de `fsync` a mano; F-2, las consultas entre
  encargos obligan a leer todos los ficheros.

### Mismo encargo en varias pestañas (las de ADR-0006)

- **Versión optimista.** A favor: protege también con dos procesos. En contra: el cambio
  rechazado hay que rehacerlo.
- **Una sola instancia de cada encargo en el proceso.** A favor: ningún cambio se pisa
  ni se rechaza; lo más sencillo con un proceso y un usuario. En contra: otra pestaña
  puede mostrar valores viejos hasta repintarse; no protege con dos procesos.
- **Una sola sesión.** En contra: molesta al diseñador (RNF-2).

### De dónde sale el importe total de la lista (de ADR-0014, H-12)

#### A. El dominio calcula el total al listar

- **A favor:** F-8 y F-16, un solo sitio calcula, y la lista, el desglose y el PDF
  coinciden siempre; F-1, sin datos derivados que mantener ni recalcular en las
  migraciones; F-12, unos 130 ms medidos en el peor caso.
- **En contra:** el coste crece con el número de encargos.

#### B. El dominio calcula el total al guardar y se guarda como dato derivado

- **A favor:** F-12, la lista no depende del tamaño de los encargos.
- **En contra:** F-1 y F-8, un dato derivado que toda migración que cambie un cálculo
  tiene que recalcular, o la lista mentirá sin que se note.

#### C. SQL calcula el total

- **En contra:** F-16 y F-8, repite las reglas fuera del dominio; con ADR-0012, SQL no
  puede sumar texto.

### Cómo se confirma cada cambio en disco (nuevo, AR-2)

- **Diario clásico con `synchronous=FULL` (el de ADR-0014).** A favor: es el valor por
  defecto y evita la corrupción. En contra: F-10, la transacción se confirma al borrar
  el diario, y ese borrado puede no haber llegado al disco si se va la luz justo
  después: al reiniciar, SQLite deshace la transacción.
- **Diario clásico con `synchronous=EXTRA`.** A favor: F-10, además de lo que hace
  `FULL`, sincroniza el directorio después de borrar el diario, y la documentación lo
  da por duradero; F-1, cambia una línea. En contra: un `fsync` más por escritura, que
  a la escala de F-12 no se nota.
- **Modo WAL con `synchronous=FULL`.** A favor: F-10, también es duradero. En contra:
  F-1, la base de datos pasa a ser tres ficheros (`-wal` y `-shm`), lo que complica las
  copias que hace el diseñador (PA-5), sin ganar nada a esta escala.

## Decisión

SQLite con el módulo `sqlite3`, detrás de un repositorio; una sola instancia de cada
encargo en el proceso; y el importe total de la lista lo calcula el dominio al listar
(A); cada cambio se confirma con el diario clásico y `synchronous=EXTRA`. El motivo
principal son F-10 y F-16 sin perder F-1, como en ADR-0014; para la lista, F-8: un único
sitio calcula y no hay nada derivado que se desincronice; y para la durabilidad, F-10:
es el único ajuste del diario clásico que no pierde el último cambio ante un apagón.

Cómo se aplica:

- **Repositorio:** una interfaz abstracta (`Protocol`) junto al dominio, con operaciones
  en términos del dominio (guardar un encargo, obtenerlo, listar los encargos para la
  lista de RF-5, dar el siguiente número de RF-2). La implementación con SQLite vive en
  la capa de persistencia y es la única que importa `sqlite3`. Los tests que no prueban
  la persistencia usan una implementación en memoria.
- **Guardado:** cada cambio confirmado guarda el encargo entero en una sola
  transacción. Un encargo es pequeño (hasta 10 entregables × 12 órdenes), así que no
  hace falta seguir qué ha cambiado.
- **Cantidades (ADR-0012):** horas y tarifas en columnas `TEXT` con el texto del
  `Decimal` normalizado a 2 decimales. Ningún importe calculado se guarda: se recalcula.
- **Lista (H-12):** la lista pide a cada encargo su total al módulo de cálculo del
  dominio, el mismo que usan el desglose y el PDF. Para un encargo abierto en memoria se
  usa esa instancia. SQL no calcula importes.
- **Instancia única:** los encargos abiertos se mantienen en una pieza entre la interfaz
  y el repositorio, que entrega a todas las pestañas el mismo objeto del dominio. Un
  cambio en una pestaña toca solo su dato y guarda el objeto común. Que las otras vistas
  se repinten es un detalle de la interfaz.
- **Bloqueo en el dominio:** las operaciones que cambian un encargo con «PDF generado»
  lanzan un error en el dominio, venga de donde venga la orden (RF-40).
- **Durabilidad:** diario clásico de SQLite (`journal_mode=DELETE`) con
  `synchronous=EXTRA`, sin modo WAL. Cada escritura es su propia transacción y, al
  volver, está en disco aunque se vaya la luz.
- **Esquema versionado:** desde la iteración 0, la versión del esquema se guarda en
  `PRAGMA user_version`. Las migraciones están numeradas en el código y se aplican al
  arrancar, cada una en su transacción. Antes de migrar se hace una copia con
  `Connection.backup()` junto a la base de datos. Si la base de datos tiene una versión
  mayor que la que conoce la herramienta, no arranca.
- **Copias del catálogo desde E1:** el esquema guarda desde el principio los textos de
  cada entregable y la descripción y la tarifa fijadas de cada orden en el encargo, no
  referencias al catálogo.
- **Ubicación:** un fichero en el directorio de datos montado desde el equipo (ADR-0008).

SQLAlchemy sería la opción correcta si el producto crece con entidades y relaciones
propias (clientes, facturas, informes); gracias a ADR-0003, ese cambio solo tocaría la
capa de persistencia. La versión optimista, si dos procesos pudieran usar el mismo
fichero. Guardar el total al guardar (B), si la lista creciera mucho más allá de 500
encargos o la medición de RNF-6 mostrara que cargar y calcular se come el margen, con la
regla de que toda migración que cambie un cálculo recalcula los totales.

## Consecuencias

- **Buenas:** atomicidad y durabilidad sin código propio; sin paquetes añadidos; el
  dominio y la interfaz no dependen de SQLite; los tests usan bases de datos temporales
  o un repositorio en memoria; ninguna pestaña pisa los cambios de otra; el bloqueo de
  RF-40 no depende de la interfaz; el esquema puede cambiar después de medir M-1 sin
  perder los encargos; el total de la lista coincide siempre con el desglose y el PDF, y
  un cambio en las reglas de cálculo no necesita migrar datos.
- **Malas:**
  - la traducción entre objetos y filas, y las migraciones, se escriben y mantienen a
    mano;
  - listar carga todos los encargos y calcula sus totales cada vez;
  - el fichero tiene que estar en un sistema de ficheros local: SQLite no es fiable
    sobre sistemas de ficheros de red;
  - una copia del fichero hecha mientras la herramienta escribe puede salir a medias;
    se acepta, porque las copias son cosa del diseñador (PA-5);
  - otra pestaña con el mismo encargo puede mostrar valores viejos hasta que se repinte;
  - la instancia única no protege si dos procesos usan el mismo directorio de datos;
  - cada escritura hace un `fsync` más, el del directorio;
  - un corte de luz no se puede provocar en los tests: solo se comprueba el ajuste.
- **Sobre las decisiones aplazadas:**
  - D-11: queda abierta; el PDF usa el mismo módulo de cálculo, y el orden entre
    escribir el PDF y bloquear el encargo (H-4) se decide allí.

## Qué haría cambiar la decisión

- Que el alcance añada entidades con relaciones propias más allá del encargo (clientes,
  facturas, informes), como podría pasar al recuperar las entradas de PA-6: se revisa
  SQLAlchemy.
- Que la prueba de cierre forzado de RNF-7 pierda un cambio confirmado.
- Que la medición de RNF-6 muestre que el `fsync` del directorio retrasa el guardado de
  forma que se note: se revisa el modo WAL.
- Que la lista de 500 encargos, medida de extremo a extremo con la vista real en la
  iteración 0, tarde más de 2 segundos (RNF-6): primero se mide dónde se va el tiempo.
  Si es cargar y calcular, se pasa a guardar el total como dato derivado (B); si es la
  consulta, se revisa la persistencia; si es dibujar la lista, se revisa la vista
  (ADR-0004).
- Que dos procesos puedan usar el mismo directorio de datos: se añade la versión
  optimista.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| La imagen `python:3.14-slim` trae SQLite 3.46.1 en el módulo `sqlite3` | ejecución en la imagen | 28/11/2026 |
| Transacciones atómicas aunque se interrumpan por un fallo del sistema o un corte de luz | https://www.sqlite.org/atomiccommit.html | 28/11/2026 |
| `synchronous=FULL`, el valor por defecto con diario clásico, evita la corrupción ante un fallo o un corte; WAL con `NORMAL` pierde durabilidad | https://www.sqlite.org/pragma.html | 28/11/2026 |
| Con diario clásico, `FULL` no es necesariamente duradero ante un corte de luz y la última transacción puede deshacerse al reiniciar; `EXTRA` sincroniza además el directorio tras borrar el diario y es duradero; en WAL, `EXTRA` no se diferencia de `FULL` | https://www.sqlite.org/pragma.html | 10/12/2026 |
| La imagen acepta `synchronous=EXTRA` (valor 3) con `journal_mode=DELETE` | ejecución en la imagen, SQLite 3.46.1 | 11/12/2026 |
| SQLite no tiene tipo decimal; una columna `NUMERIC` puede convertir los valores | https://www.sqlite.org/datatype3.html | 28/11/2026 |
| El bloqueo de ficheros en sistemas de ficheros de red no es fiable | https://www.sqlite.org/faq.html | 28/11/2026 |
| `PRAGMA user_version`: entero de la cabecera que la aplicación usa como quiera | https://www.sqlite.org/pragma.html | 01/12/2026 |
| `sqlite3`: `Connection.backup()` copia la base de datos aunque se esté usando | https://docs.python.org/3.14/library/sqlite3.html | 01/12/2026 |
| SQLAlchemy 2.1.9, Alembic 1.20.1; mapear dataclasses existentes es «Legacy Feature» | https://pypi.org/, https://docs.sqlalchemy.org/en/21/orm/dataclasses.html | 28/11/2026 |
| NiceGUI construye la vista de cada pestaña por separado; en la prueba de concepto de D-4 las pestañas compartían el mismo objeto del encargo | prueba de concepto, rama `poc/d4-nicegui` | 27/11/2026 |
| Leer de SQLite 500 encargos × 10 entregables × 12 órdenes (60.000 órdenes, horas y tarifas como texto), convertir a `Decimal` y calcular el total de cada uno con redondeo por orden, recargo e IVA: de 126 a 131 ms en tres pasadas | ejecución en `python:3.14-slim` con SQLite 3.46.1 | 07/12/2026 |

- **No comprobado:** el tiempo con los objetos completos del dominio y la vista real.
  En la iteración 0 se comprueba que un cierre forzado conserva todos los cambios
  confirmados, que dos pestañas con el mismo encargo no se pisan, que el dominio rechaza
  cambios en un encargo con «PDF generado», que una migración se aplica con su copia
  previa, y cuánto tarda la lista de 500 encargos de extremo a extremo.
