# ADR-0006 · SQLite con repositorio, instancia única de cada encargo y esquema versionado

**Fecha:** 01/12/2026 · **Estado:** Reemplazado por ADR-0014 · **Decisión:** D-5 · **Nivel:** Fundacional
**Reemplaza a:** ADR-0005

## Contexto

ADR-0005 decidió guardar los encargos en SQLite, con el módulo `sqlite3`, detrás de un
repositorio. La revisión adversarial de la arquitectura del 28/11/2026 no cuestionó esa
elección, pero encontró reglas que faltaban
([hallazgos](../hallazgos-decisiones.md)):

- H-1: dos pestañas con el mismo encargo pueden pisarse cambios confirmados y saltarse
  el bloqueo de RF-40;
- H-5: no hay versión del esquema, y las copias del catálogo de RF-39 están en E5
  aunque E1 ya añade entregables;
- H-6: el disparador de RNF-6 apuntaba a la persistencia cuando el riesgo está en la
  interfaz.

Este ADR repite la decisión de ADR-0005 y añade esas reglas.

Qué se guarda: por cada encargo, la cabecera (número, cliente, proyecto, fecha de
comienzo, estado, urgencia, plazos manuales y fecha del último PDF), sus entregables con
los textos copiados del catálogo, las órdenes de cada entregable con sus horas, la
descripción y la tarifa fijadas de cada orden en el encargo (RF-39, RF-16) y la
documentación elegida. Los catálogos y los datos del diseñador no se guardan aquí: se
leen de ficheros (RF-33, D-8). La escala es de 500 encargos y un usuario.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — clases con responsabilidades separadas; F-4 —
Docker en local, sin servicios externos; F-5 — que se pueda probar bien; F-7 — datos en
directorios del equipo; F-8 — céntimos exactos; F-10 — cada cambio se guarda solo y
sobrevive a un cierre forzado o un apagado (RNF-7); F-12 — escala pequeña (RNF-6: lista
de 500 encargos en 2 segundos o menos).
Decisiones previas que limitan: ADR-0001 — imagen Docker local, sin servicios externos;
ADR-0003 — un solo proceso, y el dominio no puede depender del mecanismo de
persistencia; ADR-0004 — Python 3.14 con NiceGUI, que construye una vista por pestaña, y
`decimal` para los importes.
Condiciones que debe respetar: D-6 — leer y escribir en directorios montados desde el
equipo, locales y no de red; D-8 — configuración en ficheros de texto editados fuera de
la herramienta; D-9 — aritmética decimal exacta, y guardar los importes sin perder
exactitud; D-10 y D-12 — tests sin intervención, dentro del contenedor.

## Opciones consideradas

### Dónde y cómo se guarda

Se descarta de entrada SQLModel: sus modelos son a la vez modelo de datos y de base de
datos, lo que mete la persistencia en el dominio, contra ADR-0003.

#### A. SQLite 3 con el módulo `sqlite3` de la biblioteca estándar, detrás de un repositorio

Un repositorio escrito a mano traduce entre las clases del dominio y las tablas, y es lo
único que conoce SQL.

- **A favor:** F-10, SQLite garantiza transacciones atómicas y duraderas frente a un
  cierre o un apagado; F-16, el dominio no sabe nada de la base de datos; F-1, unas
  pocas tablas con SQL sencillo, sin nada nuevo que aprender; F-4, sin paquetes
  añadidos; F-2, admite consultas entre encargos y un esquema que crece; F-12, el
  resumen de la lista sale de una consulta.
- **En contra:** F-1, la traducción entre objetos y filas y las migraciones del esquema
  se escriben a mano; copiar el fichero mientras la herramienta escribe puede dar una
  copia a medias (las copias las hace el diseñador, PA-5).

#### B. SQLite con SQLAlchemy 2.1.9 (ORM) y Alembic 1.20.1

- **A favor:** F-2, es lo que mejor escala si el modelo crece con muchas entidades y
  relaciones; el ORM genera la traducción entre objetos y filas, y Alembic las
  migraciones.
- **En contra:** F-16, lo natural en SQLAlchemy 2 es el mapeo declarativo, que va dentro
  de las clases; mapear dataclasses ya existentes está marcado como «Legacy Feature», y
  la alternativa es mantener modelos del ORM separados del dominio con su traducción,
  casi el mismo trabajo que escribir el SQL; F-1, curva de aprendizaje del ORM y de
  Alembic, con poca experiencia previa del equipo; F-8, cómo trata SQLite el tipo
  `Numeric` no se ha comprobado.

#### C. Un fichero JSON por encargo, con reemplazo atómico

- **A favor:** F-1, el menos código; F-7 y PA-5, ficheros legibles y cada uno siempre
  entero, lo que facilita las copias; F-8, importes como cadenas leídas con
  `parse_float=decimal.Decimal`.
- **En contra:** F-10, la durabilidad frente a un apagado depende de hacer `fsync` del
  fichero y del directorio a mano, fácil de equivocar; F-2, las consultas entre encargos
  obligan a leer todos los ficheros o a mantener un índice a mano.

### Mismo encargo abierto en varias pestañas (H-1)

#### a. Versión optimista

El encargo lleva un número de versión y el guardado solo se aplica si no ha cambiado
desde que se cargó; si no, se rechaza, se avisa y se recarga.

- **A favor:** protege también si dos procesos usan el mismo fichero.
- **En contra:** F-10, el cambio rechazado hay que volver a hacerlo; F-1, una columna y
  un conflicto más que gestionar en la interfaz.

#### b. Una sola instancia de cada encargo en el proceso

Una pieza entre la interfaz y el repositorio mantiene los encargos abiertos; todas las
pestañas trabajan sobre el mismo objeto del dominio.

- **A favor:** F-10, ningún cambio confirmado se pisa ni se rechaza; F-1 y F-12, lo más
  sencillo para un proceso y un usuario (ADR-0003).
- **En contra:** otra pestaña puede mostrar valores viejos hasta que se repinte; no
  protege si dos procesos usan el mismo fichero.

#### c. Una sola sesión

- **A favor:** no hay dos vistas del mismo encargo.
- **En contra:** F-1 y RNF-2, molesta al diseñador, y al recargar la página la sesión
  anterior puede no haberse cerrado todavía.

## Decisión

A con b: SQLite con el módulo `sqlite3`, detrás de un repositorio, y una sola instancia
de cada encargo en el proceso. El motivo principal son F-10 y F-16 sin perder F-1:
SQLite garantiza que cada cambio confirmado sobrevive a un cierre o un apagado, el
repositorio deja el dominio limpio sin forzar el estilo natural de un ORM, y la instancia
única evita que una pestaña pise a otra sin añadir conflictos que gestionar.

Cómo se aplica:

- **Repositorio:** una interfaz abstracta (`Protocol`) junto al dominio, con operaciones
  en términos del dominio (guardar un encargo, obtenerlo, listar el resumen de RF-5,
  dar el siguiente número de RF-2). La implementación con SQLite vive en la capa de
  persistencia y es la única que importa `sqlite3`. Los tests que no prueban la
  persistencia usan una implementación en memoria.
- **Guardado:** cada cambio confirmado guarda el encargo entero en una sola
  transacción. Un encargo es pequeño (hasta 10 entregables × 12 órdenes), así que no
  hace falta seguir qué ha cambiado.
- **Instancia única (H-1):** los encargos abiertos se mantienen en una pieza entre la
  interfaz y el repositorio, que entrega a todas las pestañas el mismo objeto del
  dominio. Un cambio en una pestaña toca solo su dato y guarda el objeto común. Que las
  otras vistas abiertas se repinten es un detalle de la interfaz.
- **Bloqueo en el dominio (H-1):** las operaciones que cambian un encargo con «PDF
  generado» lanzan un error en el dominio, venga de donde venga la orden; la vista
  desactivar los campos no basta (RF-40).
- **Durabilidad:** diario clásico de SQLite con `synchronous=FULL`, sin modo WAL, que
  pierde durabilidad con `synchronous=NORMAL`.
- **Esquema versionado (H-5):** desde la iteración 0, la versión del esquema se guarda
  en `PRAGMA user_version`. Las migraciones están numeradas en el código y se aplican al
  arrancar, cada una en su transacción. Antes de migrar se hace una copia de la base de
  datos con `Connection.backup()` en un fichero junto a ella. No sustituye a las copias
  de seguridad del diseñador (PA-5): protege los encargos guardados, como los medidos
  para M-1, si una migración sale mal. Si la base de datos tiene una versión mayor que
  la que conoce la herramienta, no arranca.
- **Copias del catálogo desde E1 (H-5):** el esquema guarda desde el principio los
  textos de cada entregable y la descripción y la tarifa fijadas de cada orden en el
  encargo, no referencias al catálogo, aunque la historia de RF-39 esté en E5.
- **Ubicación:** un fichero en el directorio de datos montado desde el equipo; cómo se
  indica lo decide D-6.

Un ORM no facilitaría la lógica de negocio: con ADR-0003 vive en clases de Python que no
saben nada de la base de datos. Solo ahorraría código dentro de la capa de persistencia,
que aquí es pequeña.

SQLAlchemy sería la opción correcta si el producto crece con entidades y relaciones
propias (clientes, facturas, informes); SQLAlchemy Core, sin ORM, sería un punto
intermedio. Gracias a ADR-0003, ese cambio solo tocaría la capa de persistencia. JSON
por encargo lo sería si nunca hicieran falta consultas entre encargos y se aceptara
escribir la durabilidad a mano. La versión optimista sería la correcta si dos procesos
pudieran usar el mismo fichero.

## Consecuencias

- **Buenas:** atomicidad y durabilidad sin código propio; sin paquetes añadidos; el
  dominio y la interfaz no dependen de SQLite; los tests usan bases de datos temporales
  o un repositorio en memoria; ninguna pestaña pisa los cambios de otra; el bloqueo de
  RF-40 no depende de la interfaz; el esquema puede cambiar después de medir M-1 sin
  perder los encargos ni reiniciar la serie de números (RF-2).
- **Malas:**
  - la traducción entre objetos y filas, y las migraciones, se escriben y mantienen a
    mano;
  - SQLite no tiene tipo decimal y una columna `NUMERIC` puede convertir valores: los
    importes se guardan como texto del decimal o en céntimos enteros;
  - el fichero tiene que estar en un sistema de ficheros local: SQLite no es fiable
    sobre sistemas de ficheros de red;
  - una copia del fichero hecha mientras la herramienta escribe puede salir a medias;
    se acepta, porque las copias son cosa del diseñador (PA-5);
  - otra pestaña con el mismo encargo puede mostrar valores viejos hasta que se repinte;
  - la instancia única no protege si dos procesos usan el mismo directorio de datos.
- **Sobre las decisiones aplazadas:**
  - D-6: queda abierta; el modo de demostración sin directorio de datos (RNF-7) puede
    usar una base de datos dentro del contenedor.
  - D-8: queda abierta; los catálogos y los datos del diseñador siguen en ficheros de
    texto, fuera de la base de datos.
  - D-9: queda abierta, con su condición de guardar los importes sin perder exactitud.
  - D-10 y D-12: quedan abiertas; los tests no necesitan servicios externos.
  - D-11: queda abierta; el orden entre escribir el PDF y bloquear el encargo (H-4) se
    decide allí.
  - D-7: no le afecta.

## Qué haría cambiar la decisión

- Que el alcance añada entidades con relaciones propias más allá del encargo (clientes,
  facturas, informes), como podría pasar al recuperar las entradas de PA-6: se revisa
  SQLAlchemy.
- Que la prueba de cierre forzado de RNF-7 pierda un cambio confirmado.
- Que la lista de 500 encargos, medida de extremo a extremo con la vista real en la
  iteración 0, tarde más de 2 segundos (RNF-6): primero se mide dónde se va el tiempo.
  Si es la consulta, se revisa esta decisión; si es dibujar la lista, se revisa la vista
  (ADR-0004), por ejemplo con un componente de tabla.
- Que dos procesos puedan usar el mismo directorio de datos, por ejemplo dos
  contenedores arrancados a la vez: se añade la versión optimista.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| SQLite 3.54.1 es la última versión (16/10/2026) | https://www.sqlite.org/index.html, https://www.sqlite.org/chronology.html | 28/11/2026 |
| La imagen `python:3.14-slim` trae SQLite 3.46.1 en el módulo `sqlite3` | ejecución en la imagen | 28/11/2026 |
| Transacciones atómicas aunque se interrumpan por un fallo del sistema o un corte de luz | https://www.sqlite.org/atomiccommit.html | 28/11/2026 |
| `synchronous=FULL`, el valor por defecto con diario clásico, evita la corrupción ante un fallo o un corte; WAL con `NORMAL` pierde durabilidad | https://www.sqlite.org/pragma.html | 28/11/2026 |
| SQLite no tiene tipo decimal; una columna `NUMERIC` puede convertir los valores | https://www.sqlite.org/datatype3.html | 28/11/2026 |
| El bloqueo de ficheros en sistemas de ficheros de red no es fiable | https://www.sqlite.org/faq.html | 28/11/2026 |
| `PRAGMA user_version`: entero de la cabecera que la aplicación usa como quiera; SQLite no lo usa | https://www.sqlite.org/pragma.html | 01/12/2026 |
| `sqlite3`: adaptadores de tipos propios (`register_adapter`) y control de transacciones con `autocommit` | https://docs.python.org/3.14/library/sqlite3.html | 28/11/2026 |
| `sqlite3`: `Connection.backup()` copia la base de datos aunque se esté usando | https://docs.python.org/3.14/library/sqlite3.html | 01/12/2026 |
| SQLAlchemy 2.1.9 (16/11/2026), Alembic 1.20.1 (22/10/2026), SQLModel 0.0.50 | https://pypi.org/project/sqlalchemy/, https://pypi.org/project/alembic/, https://pypi.org/project/sqlmodel/ | 28/11/2026 |
| SQLAlchemy: mapeo imperativo con `registry.map_imperatively()` | https://docs.sqlalchemy.org/en/21/orm/mapping_styles.html | 28/11/2026 |
| SQLAlchemy: mapear dataclasses ya existentes es «Legacy Feature», sustituida por el mapeo declarativo de dataclasses | https://docs.sqlalchemy.org/en/21/orm/dataclasses.html | 28/11/2026 |
| `os.replace` es atómico (requisito POSIX); `json` lee decimales con `parse_float=decimal.Decimal` | https://docs.python.org/3.14/library/os.html, https://docs.python.org/3.14/library/json.html | 28/11/2026 |
| NiceGUI construye la vista de cada pestaña por separado; en la prueba de concepto de D-4 las pestañas compartían el mismo objeto del encargo | prueba de concepto, rama `poc/d4-nicegui` | 27/11/2026 |

- **No comprobado:** cómo trata SQLite el tipo `Numeric` de SQLAlchemy. En la iteración
  0, el esqueleto andante, se comprueba que un cierre forzado conserva todos los cambios
  confirmados, que dos pestañas con el mismo encargo no se pisan, que el dominio rechaza
  cambios en un encargo con «PDF generado», que una migración se aplica con su copia
  previa, y cuánto tarda la lista de 500 encargos de extremo a extremo.
