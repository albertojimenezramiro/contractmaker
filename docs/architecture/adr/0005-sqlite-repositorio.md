# ADR-0005 · SQLite con el módulo `sqlite3`, detrás de un repositorio

**Fecha:** 28/11/2026 · **Estado:** Reemplazado por ADR-0006 · **Decisión:** D-5 · **Nivel:** Fundacional

## Contexto

Con Python 3.14 y NiceGUI decididos (ADR-0004), hay que decidir dónde y cómo se guardan
los encargos y cada cambio. Por cada encargo se guardan la cabecera (número, cliente,
proyecto, fecha de comienzo, estado, urgencia, plazos manuales y fecha del último PDF),
sus entregables con los textos copiados del catálogo, las órdenes de cada entregable con
sus horas, la descripción y la tarifa fijadas de cada orden en el encargo (RF-39,
RF-16) y la documentación elegida. Los catálogos y los datos del diseñador no se guardan
aquí: se leen de ficheros (RF-33, D-8). La escala es de 500 encargos y un usuario.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — clases con responsabilidades separadas; F-4 —
Docker en local, sin servicios externos; F-5 — que se pueda probar bien; F-7 — datos en
directorios del equipo; F-8 — céntimos exactos; F-10 — cada cambio se guarda solo y
sobrevive a un cierre forzado o un apagado (RNF-7); F-12 — escala pequeña (RNF-6: lista
de 500 encargos en 2 segundos o menos).
Decisiones previas que limitan: ADR-0001 — imagen Docker local, sin servicios externos;
ADR-0003 — el dominio no puede depender del mecanismo de persistencia; ADR-0004 — Python
3.14, con `decimal` para los importes.
Condiciones que debe respetar: D-6 — leer y escribir en directorios montados desde el
equipo; D-8 — configuración en ficheros de texto editados fuera de la herramienta; D-9 —
aritmética decimal exacta; D-10 y D-12 — tests sin intervención, dentro del contenedor.

## Opciones consideradas

Se descarta de entrada SQLModel: sus modelos son a la vez modelo de datos y de base de
datos, lo que mete la persistencia en el dominio, contra ADR-0003.

### A. SQLite 3 con el módulo `sqlite3` de la biblioteca estándar, detrás de un repositorio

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

### B. SQLite con SQLAlchemy 2.1.9 (ORM) y Alembic 1.20.1

- **A favor:** F-2, es lo que mejor escala si el modelo crece con muchas entidades y
  relaciones; el ORM genera la traducción entre objetos y filas, y Alembic las
  migraciones.
- **En contra:** F-16, lo natural en SQLAlchemy 2 es el mapeo declarativo, que va dentro
  de las clases; mapear dataclasses ya existentes está marcado como «Legacy Feature», y
  la alternativa es mantener modelos del ORM separados del dominio con su traducción,
  casi el mismo trabajo que escribir el SQL; F-1, curva de aprendizaje del ORM y de
  Alembic, con poca experiencia previa del equipo; F-8, cómo trata SQLite el tipo
  `Numeric` no se ha comprobado.

### C. Un fichero JSON por encargo, con reemplazo atómico

- **A favor:** F-1, el menos código; F-7 y PA-5, ficheros legibles y cada uno siempre
  entero, lo que facilita las copias; F-8, importes como cadenas leídas con
  `parse_float=decimal.Decimal`.
- **En contra:** F-10, la durabilidad frente a un apagado depende de hacer `fsync` del
  fichero y del directorio a mano, fácil de equivocar; F-2, las consultas entre encargos
  obligan a leer todos los ficheros o a mantener un índice a mano.

## Decisión

A: SQLite con el módulo `sqlite3`, detrás de un repositorio. El motivo principal son F-10
y F-16 sin perder F-1: SQLite garantiza que cada cambio confirmado sobrevive a un cierre
o un apagado, el repositorio deja el dominio limpio sin forzar el estilo natural de un
ORM, y son pocas tablas con SQL sencillo.

Cómo se aplica:

- **Repositorio:** una interfaz abstracta (`Protocol`) junto al dominio, con operaciones
  en términos del dominio (guardar un encargo, obtenerlo, listar el resumen de RF-5,
  dar el siguiente número de RF-2). La implementación con SQLite vive en la capa de
  persistencia y es la única que importa `sqlite3`. Los tests que no prueban la
  persistencia usan una implementación en memoria.
- **Guardado:** cada cambio confirmado guarda el encargo entero en una sola
  transacción. Un encargo es pequeño (hasta 10 entregables × 12 órdenes), así que no
  hace falta seguir qué ha cambiado.
- **Durabilidad:** diario clásico de SQLite con `synchronous=FULL`, sin modo WAL, que
  pierde durabilidad con `synchronous=NORMAL`.
- **Ubicación:** un fichero en el directorio de datos montado desde el equipo; cómo se
  indica lo decide D-6.

Un ORM no facilitaría la lógica de negocio: con ADR-0003 vive en clases de Python que no
saben nada de la base de datos. Solo ahorraría código dentro de la capa de persistencia,
que aquí es pequeña.

SQLAlchemy sería la opción correcta si el producto crece con entidades y relaciones
propias (clientes, facturas, informes); SQLAlchemy Core, sin ORM, sería un punto
intermedio. Gracias a ADR-0003, ese cambio solo tocaría la capa de persistencia. JSON
por encargo lo sería si nunca hicieran falta consultas entre encargos y se aceptara
escribir la durabilidad a mano.

## Consecuencias

- **Buenas:** atomicidad y durabilidad sin código propio; sin paquetes añadidos; el
  dominio y la interfaz no dependen de SQLite; los tests usan bases de datos temporales
  o un repositorio en memoria.
- **Malas:**
  - la traducción entre objetos y filas, y las migraciones del esquema cuando cambie, se
    escriben y mantienen a mano;
  - SQLite no tiene tipo decimal y una columna `NUMERIC` puede convertir valores: los
    importes se guardan como texto del decimal o en céntimos enteros;
  - el fichero tiene que estar en un sistema de ficheros local: SQLite no es fiable
    sobre sistemas de ficheros de red;
  - una copia del fichero hecha mientras la herramienta escribe puede salir a medias;
    se acepta, porque las copias son cosa del diseñador (PA-5).
- **Sobre las decisiones aplazadas:**
  - D-6: queda abierta; su condición se precisa: directorios montados locales, no de
    red. El modo de demostración sin directorio de datos (RNF-7) puede usar una base de
    datos dentro del contenedor.
  - D-8: queda abierta; los catálogos y los datos del diseñador siguen en ficheros de
    texto, fuera de la base de datos.
  - D-9: queda abierta; su condición se precisa: la persistencia guarda los importes sin
    perder exactitud.
  - D-10 y D-12: quedan abiertas; los tests no necesitan servicios externos.
  - D-7 y D-11: no les afecta.

## Qué haría cambiar la decisión

Que el alcance añada entidades con relaciones propias más allá del encargo (clientes,
facturas, informes), como podría pasar al recuperar las entradas de PA-6: se revisa
SQLAlchemy. Que la prueba de cierre forzado de RNF-7 pierda un cambio confirmado. Que la
lista de 500 encargos tarde más de 2 segundos (RNF-6).

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| SQLite 3.54.1 es la última versión (16/10/2026) | https://www.sqlite.org/index.html, https://www.sqlite.org/chronology.html | 28/11/2026 |
| La imagen `python:3.14-slim` trae SQLite 3.46.1 en el módulo `sqlite3` | ejecución en la imagen | 28/11/2026 |
| Transacciones atómicas aunque se interrumpan por un fallo del sistema o un corte de luz | https://www.sqlite.org/atomiccommit.html | 28/11/2026 |
| `synchronous=FULL`, el valor por defecto con diario clásico, evita la corrupción ante un fallo o un corte; WAL con `NORMAL` pierde durabilidad | https://www.sqlite.org/pragma.html | 28/11/2026 |
| SQLite no tiene tipo decimal; una columna `NUMERIC` puede convertir los valores | https://www.sqlite.org/datatype3.html | 28/11/2026 |
| El bloqueo de ficheros en sistemas de ficheros de red no es fiable | https://www.sqlite.org/faq.html | 28/11/2026 |
| `sqlite3`: adaptadores de tipos propios (`register_adapter`) y control de transacciones con `autocommit` | https://docs.python.org/3.14/library/sqlite3.html | 28/11/2026 |
| SQLAlchemy 2.1.9 (16/11/2026), Alembic 1.20.1 (22/10/2026), SQLModel 0.0.50 | https://pypi.org/project/sqlalchemy/, https://pypi.org/project/alembic/, https://pypi.org/project/sqlmodel/ | 28/11/2026 |
| SQLAlchemy: mapeo imperativo con `registry.map_imperatively()` | https://docs.sqlalchemy.org/en/21/orm/mapping_styles.html | 28/11/2026 |
| SQLAlchemy: mapear dataclasses ya existentes es «Legacy Feature», sustituida por el mapeo declarativo de dataclasses | https://docs.sqlalchemy.org/en/21/orm/dataclasses.html | 28/11/2026 |
| `os.replace` es atómico (requisito POSIX); `json` lee decimales con `parse_float=decimal.Decimal` | https://docs.python.org/3.14/library/os.html, https://docs.python.org/3.14/library/json.html | 28/11/2026 |

- **No comprobado:** cómo trata SQLite el tipo `Numeric` de SQLAlchemy; cuánto tarda en
  la práctica la lista de 500 encargos y si un cierre forzado conserva todos los cambios
  confirmados. Esto último se comprueba en la iteración 0, el esqueleto andante.
