# ADR-0009 · Configuración en TOML, con respaldo por bloques y validación al arrancar

**Fecha:** 07/12/2026 · **Estado:** Aceptado · **Decisión:** D-8 · **Nivel:** Transversal

## Contexto

Hay que decidir en qué formato están los ficheros con los datos del diseñador y los
catálogos, y cómo los lee la herramienta.

Lo que pide el PRD: RF-33, el nombre, el email, el IBAN y la firma del diseñador, y los
catálogos (descripción, nombre corto y órdenes habituales de cada tipo de entregable),
se toman de ficheros que se editan fuera de la herramienta; el repositorio trae datos y
firma de ejemplo, que se usan si no se indican otros, y los datos reales van en ficheros
propios, fuera del repositorio; un cambio vale para lo generado después de reiniciar.
RF-32, los catálogos cargados con el contenido actual: 8 tipos de entregable, 6 de
documentación y 29 órdenes de trabajo con código único y tarifa, en 7 categorías. RF-30,
con unos datos propios sin firma no se genera el PDF. RF-39, los encargos conservan los
valores del catálogo del momento. El diseñador tiene nivel técnico alto y acepta editar
ficheros de texto (PRD §2). Gestionar los catálogos desde la herramienta está fuera del
alcance.

Es poco contenido: las descripciones de entregable son de un párrafo, las de
documentación de una frase, y la plantilla tiene órdenes con tarifa 0,00 €. El texto de
la plantilla del contrato no entra aquí, sino en D-11.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-5 — que se pueda probar bien; F-7 — configuración
propia en directorios del equipo, fuera del repositorio; F-8 — cálculos exactos al
céntimo; F-13 — castellano, con formatos españoles; F-15 — lo mantiene el propio
diseñador.
Decisiones previas que limitan: ADR-0004 — Python 3.14; ADR-0008 — la configuración
propia se monta en solo lectura desde un directorio opcional y, si no se indica, se usan
los ejemplos de la imagen.
Condiciones que debe respetar: D-8 — ficheros de texto editados fuera de la herramienta;
D-9 — importes exactos; D-10 — que se pueda probar sin la interfaz.

## Opciones consideradas

### A. TOML, leído con `tomllib` de la librería estándar

- **A favor:** F-1, sin dependencias; admite comentarios y textos de varias líneas, y
  las listas se escriben sin llaves ni comas entre elementos; F-8, con
  `parse_float=Decimal` la tarifa `22.10` llega como `Decimal('22.10')`, sin pasar por
  `float`; F-5, los errores de sintaxis dan línea y columna; los tipos no se adivinan:
  un texto lleva comillas y un número no.
- **En contra:** F-13, los decimales se escriben con punto; `22,50` no carga. `tomllib`
  solo lee, lo que hoy no importa porque la herramienta no escribe la configuración.

### B. YAML, con PyYAML

- **A favor:** F-1, sintaxis muy ligera.
- **En contra:** F-1, una dependencia externa; F-8, convierte los números a `float`, y
  las tarifas exactas exigen comillas o un cargador propio; los tipos se deducen solos
  (`140` es un número, `no` puede ser un booleano), lo que da errores silenciosos al
  editar a mano.

### C. CSV para las órdenes y TOML para los datos del diseñador

- **A favor:** F-15, las órdenes se editan como una hoja en LibreOffice, como hoy; la
  librería estándar lo lee.
- **En contra:** F-1, dos formatos; las órdenes habituales de cada entregable y los
  párrafos largos encajan mal en CSV; F-8 y F-13, una hoja de cálculo en castellano puede
  guardar `22,10` o cambiar el separador, y la lectura tendría que atenderlo.

## Decisión

A: TOML, leído con `tomllib`. El motivo principal es F-1 y F-8: sin dependencias y con
las tarifas exactas desde el fichero hasta el dominio. La coma decimal (F-13) se atiende
con un comentario en los ficheros de ejemplo y un mensaje de error que lo explica.

**Ficheros.** Un directorio de configuración con tres ficheros de nombre fijo:

- `disenador.toml`: nombre, email e IBAN;
- `firma.png`: la firma, junto a `disenador.toml`;
- `catalogos.toml`: las categorías con sus órdenes de trabajo (`[[categoria]]` con
  `[[categoria.orden]]`: código, descripción y tarifa), los tipos de entregable
  (`[[entregable]]`: nombre corto, descripción y la lista de códigos de sus órdenes
  habituales) y los tipos de documentación (`[[documentacion]]`: descripción). Los
  códigos se escriben como texto.

Hay dos directorios con esa estructura: el de ejemplo, en el repositorio y copiado en la
imagen, con datos y firma ficticios y los catálogos reales de 3DMagister; y el propio
del diseñador, opcional, fuera del repositorio y montado en solo lectura (ADR-0008).

**Respaldo por bloques.** Cada bloque se toma entero del directorio propio o del de
ejemplo:

- datos del diseñador: si el directorio propio tiene `disenador.toml`, se usan ese
  fichero y la `firma.png` de ese directorio; si falta la firma, la herramienta arranca
  pero no genera el PDF y lo explica (RF-30), sin tomar la firma de ejemplo. Si no hay
  `disenador.toml` propio, se usan los dos de ejemplo;
- catálogos: el `catalogos.toml` propio si existe; si no, el de ejemplo.

**Lectura y validación al arrancar.** Los ficheros se leen una vez, al arrancar, con
`parse_float=Decimal`; las tarifas escritas como enteros también se convierten a
`Decimal`. Antes de servir nada se comprueba: la sintaxis; los campos obligatorios; que
no haya códigos de orden repetidos; que cada orden empiece por el código de su categoría;
que cada orden habitual exista; que las tarifas no sean negativas y tengan como mucho 2
decimales (se aceptan las de 0 €, que la plantilla ya tiene); que el nombre, el email y
el IBAN no estén vacíos. Si algo falla, la herramienta no arranca y dice qué fichero, en
qué línea si la hay, y qué pasa.

**Un módulo propio** lee y valida, y devuelve objetos del dominio: el resto de la
aplicación no sabe que la configuración está en TOML.

B sería la opción correcta si ya hubiera otros ficheros YAML en el proyecto. C lo sería
si el catálogo se editara a menudo o lo editara alguien sin perfil técnico.

## Consecuencias

- **Buenas:** ninguna dependencia nueva; las tarifas llegan exactas; sin configurar nada
  funciona con los ejemplos (RF-33); quien pone solo sus datos y su firma sigue usando
  los catálogos de la imagen; un error en un fichero se ve al arrancar, con su sitio, y
  no al generar un PDF; la carga se prueba sin la interfaz.
- **Malas:**
  - los decimales van con punto, en contra de la costumbre española;
  - quien quiera cambiar una sola tarifa tiene que copiar el `catalogos.toml` entero a
    su directorio, y deja de recibir los cambios del catálogo de la imagen;
  - un error en un fichero impide usar la herramienta hasta corregirlo;
  - los tipos de entregable y de documentación no tienen código: RF-39 copia sus textos
    al encargo, así que no hace falta para el MVP.
- **Sobre las decisiones aplazadas:**
  - D-9: queda abierta; recibe las tarifas como `Decimal` exacto.
  - D-10: queda abierta; la carga de la configuración se prueba sin arrancar la
    aplicación, con ficheros de prueba: los ejemplos cargan y coinciden con las
    plantillas (RF-32), cada error de validación da su mensaje, unos datos propios sin
    firma impiden el PDF (RF-30) y un catálogo propio sustituye al de la imagen.
  - D-11: queda abierta; el texto de la plantilla del contrato no entra aquí.

## Qué haría cambiar la decisión

Que entre en el alcance gestionar los catálogos desde la herramienta (`tomllib` no
escribe: haría falta una librería de escritura o pasar los catálogos a la base de
datos), o que en la medición el diseñador falle más de una vez al editar los ficheros,
por ejemplo por la coma decimal.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| `tomllib` está en la librería estándar desde Python 3.11, lee TOML 1.0.0 y no escribe | https://docs.python.org/3.14/library/tomllib.html | 07/12/2026 |
| `parse_float` recibe el texto de cada número decimal del TOML | https://docs.python.org/3.14/library/tomllib.html | 07/12/2026 |
| PyYAML 6.0.4 (20/11/2026) es la última versión y se instala aparte | https://pypi.org/project/PyYAML/ | 07/12/2026 |
| Con `parse_float=Decimal`, `22.10` llega como `Decimal('22.10')`; `22` llega como `int`; textos de varias líneas y eñes, correctos | ejecución en `python:3.14-slim` (Python 3.14.10) | 07/12/2026 |
| `tarifa = 22,10` da `TOMLDecodeError` con «at line 1, column 12» | ejecución en `python:3.14-slim` | 07/12/2026 |
| La plantilla tiene órdenes con tarifa 0,00 € (100-100, 110-100, 110-101, 140-107, 150-104) | `docs/flujo actual/plantillas/Presupuesto renderización arquitectónica.ods` | 07/12/2026 |

- **No comprobado:** los mensajes de error de validación propios y el respaldo por
  bloques; se comprueban en la iteración 0 o en E1, con sus tests.
