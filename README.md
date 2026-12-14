# ContractMaker

Herramienta local para que un estudio de renders arquitectónicos (3DMagister, marca
ficticia) prepare ofertas: estima los entregables por órdenes de trabajo, calcula
importes, IVA, pagos y plazos, y genera el contrato en PDF firmado. Proyecto final del
máster IA4Devs.

> Estado: esqueleto andante (I0). La herramienta arranca, crea encargos y los muestra en
> la lista; las demás funciones llegan con las épicas E1 a E6 (`docs/backlog/README.md`).

## Requisitos

- Linux con Docker.
- `curl`, solo para pasar las comprobaciones (`tests.sh`).

## Arrancar

```sh
./start.sh
```

El script construye la imagen y arranca la herramienta en <http://localhost:8080>. Solo
se puede abrir desde el propio equipo. Para pararla, pulsa Ctrl+C.

Los datos y los PDF generados se guardan en dos directorios del equipo, que el script
crea si no existen:

| Directorio | Por defecto | Para cambiarlo |
|---|---|---|
| Datos (la base de datos) | `datos/`, junto al script | `CONTRACTMAKER_DATA_DIR` |
| Salida (los PDF) | `salida/`, junto al script | `CONTRACTMAKER_OUTPUT_DIR` |

Por ejemplo, para guardar los datos fuera del clon del repositorio:

```sh
CONTRACTMAKER_DATA_DIR=~/contractmaker/datos ./start.sh
```

**El directorio de datos tiene que estar en un disco local:** ni en una carpeta de red
(NFS, SMB, una carpeta compartida montada desde el gestor de archivos) ni en una carpeta
sincronizada (Dropbox, OneDrive, Syncthing). En esos sitios la base de datos puede
corromperse y perder cambios. El script avisa si detecta una carpeta de red, pero no
puede detectar las sincronizadas.

## Configuración propia

Sin configurar nada, la herramienta usa los datos de ejemplo de `config-sample/`, con un
diseñador y una firma ficticios. Para usar los tuyos, crea un directorio **fuera del clon
del repositorio** y pon en él los ficheros que quieras cambiar:

| Fichero | Qué es |
|---|---|
| `disenador.toml` | Nombre, email e IBAN |
| `firma.png` | La firma, junto a `disenador.toml` |
| `catalogos.toml` | Órdenes de trabajo con sus tarifas, tipos de entregable y de documentación |

```sh
mkdir -p ~/contractmaker/config
cp config-sample/disenador.toml ~/contractmaker/config/
# Edita disenador.toml y pon al lado tu firma.png.
CONTRACTMAKER_CONFIG_DIR=~/contractmaker/config ./start.sh
```

- Los datos del diseñador y los catálogos van por separado: lo que no esté en tu
  directorio se toma del de ejemplo, y al arrancar se avisa por la consola
  (`AVISO: No hay catalogos.toml en …`). Si ves ese aviso sin esperarlo, revisa el
  nombre del fichero.
- Con un `disenador.toml` tuyo y sin `firma.png`, arranca y avisa de que no se podrá
  generar el PDF: nunca usa la firma de ejemplo.
- Los decimales se escriben con punto (`22.50`).
- Los ficheros se leen al arrancar: si los cambias, para la herramienta y vuelve a
  arrancarla.
- Si un fichero tiene un error, no arranca y dice cuál es, en qué línea si la sabe y qué
  pasa.
- El directorio se monta en solo lectura. Un enlace simbólico que apunte fuera de él no
  funciona.

## Modo de demostración

Si la imagen se arranca sin `CONTRACTMAKER_DATA_DIR`, los encargos se guardan dentro del
contenedor y **se pierden al pararlo**; la página de inicio lo avisa. `start.sh` siempre
pasa el directorio de datos.

```sh
docker build --tag contractmaker .
docker run --rm --publish 127.0.0.1:8080:8080 contractmaker
```

## Comprobaciones

```sh
./tests.sh
```

Construye la imagen de test y pasa, dentro del contenedor, el lint y el formato con Ruff
y los tests de los tres niveles (`tests/domain`, `tests/integration` y `tests/ui`) con
un informe de cobertura. Después arranca la imagen de producción y comprueba que
responde. Lo mismo se ejecuta en GitHub Actions en cada push y cada pull request.

Para pasar solo una parte de los tests, se añade la ruta: `./tests.sh tests/domain`.

## Entorno del editor (opcional)

Las comprobaciones de verdad son las de `./tests.sh`, dentro de Docker. Para que VS Code
reconozca las librerías, autocomplete y compruebe los tipos mientras se escribe, hace
falta un entorno local con Python 3.14 y las mismas dependencias. Se crea con
[`uv`](https://docs.astral.sh/uv/), que instala Python 3.14 sin tocar el del sistema:

```sh
uv venv --python 3.14 .venv
uv pip install --python .venv -r requirements-test.txt
```

Al abrir el repositorio, VS Code usa ese intérprete (`.vscode/settings.json`) y propone
instalar las extensiones recomendadas: Python, Pylance, que comprueba los tipos en modo
`standard`, y Ruff, que da formato y ordena los imports al guardar. Si cambian los
`requirements*.txt`, se repite el segundo comando.

## 3. Modelo de datos

### 3.1. Diagrama del modelo de datos

```mermaid
erDiagram
    Job ||--o{ Deliverable : "tiene"
    Job ||--o{ RequiredDocument : "pide al cliente"
    Job ||--o{ JobWorkOrder : "fija la descripción y la tarifa de"
    Deliverable ||--o{ EstimateLine : "se estima con"
    JobWorkOrder ||--o{ EstimateLine : "se usa en"

    Job {
        integer contract_number PK "año de creación + correlativo de 4 cifras; no editable"
        text client_name "opcional"
        text project_name "opcional"
        date start_date "opcional; solo fechas que existen"
        enum status "draft | pdf_generated"
        boolean is_rush "E4"
        integer manual_turnaround_days "opcional; solo si es urgente (E4)"
        integer manual_revision_days "opcional; solo si no es urgente (E6)"
        date contract_date "opcional; día en que se generó el último PDF (E3)"
    }
    Deliverable {
        integer id PK
        integer contract_number FK
        text short_name "copiado del tipo de entregable"
        text description "copiado del tipo de entregable"
        text note "opcional; hasta 140 caracteres"
    }
    RequiredDocument {
        integer id PK
        integer contract_number FK
        text description "copiado del catálogo"
        integer catalog_position "orden del catálogo al añadirse"
    }
    JobWorkOrder {
        integer contract_number PK,FK
        text code PK "p. ej. 140-110"
        text description "fijada al entrar en el encargo"
        decimal rate "€/h, 2 decimales; negociable (E6)"
    }
    EstimateLine {
        integer deliverable_id PK,FK
        text code PK,FK "orden fijada en el mismo encargo"
        decimal hours "2 decimales, no negativas"
    }
```

Modelo lógico del MVP. Los nombres son los del glosario («En código»), salvo
`JobWorkOrder`, `manual_turnaround_days`, `manual_revision_days` y `catalog_position`,
que son una propuesta: los fijarán los cambios de E2, E4 y E6. Hoy está implementado
solo `Job` con el número, el cliente, el proyecto y el estado (versión 1 del esquema). El
resto lo añade cada cambio de OpenSpec con su migración, que también decide los nombres
de tabla, los tipos de SQLite y cómo se aplica cada restricción
([ADR-0014](docs/architecture/adr/0014-sqlite-repositorio-totales-en-el-dominio.md),
[ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).
Ningún importe, total ni plazo calculado se guarda: los calcula el dominio. El catálogo
y los datos del diseñador no están en la base de datos: se leen de ficheros TOML
([ADR-0009](docs/architecture/adr/0009-configuracion-en-toml.md)). Por eso el modelo no
tiene claves foráneas hacia el catálogo, sino copias de sus textos (RF-39). En el código,
`RequiredDocument` ya nombra el tipo de documentación del catálogo; el cambio de E1
que implemente la documentación elegida decidirá cómo distinguir los dos.

### 3.2. Descripción de entidades principales

| Entidad | Qué es | Claves y restricciones | Requisitos |
|---|---|---|---|
| `Job` (encargo) | Lo que se registra para preparar una oferta | PK `contract_number`, que no se edita y continúa la serie sin reiniciarse al cambiar de año. Cliente, proyecto y fecha de comienzo pueden quedar vacíos | RF-1, RF-2, RF-43, RF-13, RF-20, RF-38, RF-29 |
| `Deliverable` (entregable) | Un producto concreto del encargo | PK `id`, FK al encargo (1:N). Guarda una copia de los textos del tipo de entregable, no una referencia; el mismo tipo puede repetirse | RF-9, RF-10, RF-11, RF-39 |
| `RequiredDocument` (documentación requerida) | Lo que el cliente debe aportar | PK `id`, FK al encargo (1:N). Cada tipo aparece una vez por encargo, en el orden del catálogo | RF-12, RF-39 |
| `JobWorkOrder` (orden de trabajo fijada en el encargo) | La descripción y la tarifa de una orden, tal como quedaron al entrar en el encargo | PK compuesta (encargo, código). Existe mientras la orden esté en algún entregable del encargo | RF-39, RF-16 |
| `EstimateLine` (línea de estimación) | Las horas de una orden en un entregable | PK compuesta (entregable, código). Una orden no se repite en un mismo entregable | RF-14, RF-42 |

## 4. Especificación de la API

ContractMaker no tiene una API REST ni otros endpoints que se consuman desde fuera. Es
una aplicación web local de un solo proceso
([ADR-0002](docs/architecture/adr/0002-web-local.md),
[ADR-0003](docs/architecture/adr/0003-proceso-unico-capas.md)). La interfaz se escribe
en Python con NiceGUI y se ejecuta en el servidor. El navegador y el servidor se
comunican por un WebSocket que gestiona NiceGUI: es un detalle del framework, no una
API que diseñe el proyecto. Por eso no hay especificación OpenAPI.

Si algún día hiciera falta una API, por ejemplo para un segundo cliente, ADR-0003
prevé montarla sobre el dominio, que no depende de la interfaz ni de la persistencia.

En su lugar, estos son los contratos que separan las capas: la superficie HTTP y las
dos interfaces internas por las que pasa todo. Este es su estado tras I0; crecen con
cada épica.

### 4.1. Superficie HTTP

| Ruta | Qué devuelve |
|---|---|
| `GET /` | La página de inicio: el formulario para crear un encargo y la lista de encargos |
| Cualquiera, con una cabecera `Host` distinta de `localhost` o `127.0.0.1` | `400`: la herramienta solo se abre desde el propio equipo ([ADR-0013](docs/architecture/adr/0013-sin-acceso-desde-internet-filtro-host-en-tests.md), RNF-8) |

### 4.2. De la interfaz al dominio: `OpenJobs`

Los componentes de la interfaz solo hablan con `OpenJobs`
([open_jobs.py](contractmaker/open_jobs.py)). Mantiene una única instancia de cada
encargo abierto, así que un cambio hecho en una pestaña del navegador no pisa el de
otra ([ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).

| Operación | Qué hace | Requisito |
|---|---|---|
| `create(client_name) -> Job` | Crea el encargo con el siguiente número de contrato, con el año de España | RF-1, RF-2 |
| `get(contract_number) -> Job` | Devuelve el encargo abierto, o lo carga | RF-7 |
| `save(job)` | Guarda el encargo entero en una transacción | RF-4 |
| `list_jobs() -> list[Job]` | Todos los encargos, del número más alto al más bajo | RF-5 |

### 4.3. Del dominio a la persistencia: `JobRepository`

El dominio define el repositorio como un `Protocol`
([repository.py](contractmaker/domain/repository.py)) y la persistencia lo implementa
con SQLite (`SqliteJobRepository`). Para los tests hay una versión en memoria
([ADR-0005](docs/architecture/adr/0005-sqlite-repositorio.md) y sucesores).

| Operación | Contrato |
|---|---|
| `add(job)` | Guarda un encargo nuevo; `DuplicateJobError` si el número ya existe |
| `save(job)` | Guarda el encargo entero, en una sola transacción |
| `get(contract_number) -> Job` | El encargo con ese número; `KeyError` si no existe. Cada lectura da un objeto nuevo |
| `list_jobs() -> list[Job]` | Todos los encargos, del número más alto al más bajo |
| `last_contract_number() -> int \| None` | El último número de la serie de RF-2, o `None` si no hay encargos |

## Documentación

- Producto: `docs/prd/prd.md` y el glosario, `docs/glossary.md`.
- Arquitectura: `docs/architecture/decisions.md` y sus ADR en `docs/architecture/adr/`.
- Entrega: `docs/backlog/README.md`.
