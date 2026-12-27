# ContractMaker

Herramienta local para que un estudio de renders arquitectónicos (3DMagister, marca
ficticia) prepare ofertas: estima los entregables por órdenes de trabajo, calcula
importes, IVA, pagos y plazos, y genera el contrato en PDF firmado. Proyecto final del
máster IA4Devs.

> **Estado:** esta rama, la de la Entrega 2, se corta al terminar E3 (PR #66, 24/12/2026),
> y este README cuenta el proyecto en ese punto. E1, E2 y E3, las épicas imprescindibles,
> están implementadas. La herramienta crea un encargo, estima sus entregables por órdenes
> de trabajo, calcula importes, IVA, pagos y plazos, y genera el contrato en PDF firmado.
> Después del corte, `main` ha recibido E5 (corregir una oferta ya generada), E4 (ofertas
> urgentes) y E6 (ajustar lo negociado), y el arreglo de dos textos de la interfaz que no
> estaban en castellano (RNF-10). Todo ello entra en la entrega final. Orden de entrega en
> [docs/backlog/README.md](docs/backlog/README.md).

## Índice

0. [Ficha del proyecto](#0-ficha-del-proyecto)
1. [Descripción general del producto](#1-descripción-general-del-producto)
2. [Arquitectura del sistema](#2-arquitectura-del-sistema)
3. [Modelo de datos](#3-modelo-de-datos)
4. [Especificación de la API](#4-especificación-de-la-api)
5. [Historias de usuario](#5-historias-de-usuario)
6. [Tickets de trabajo](#6-tickets-de-trabajo)
7. [Pull requests](#7-pull-requests)

Los prompts y el arnés de IA con el que se ha hecho el proyecto están en
[prompts.md](prompts.md), y el registro completo de prompts en
[docs/prompts.md](docs/prompts.md).

---

## 0. Ficha del proyecto

### **0.1. Tu nombre completo:**

Alberto Jiménez Ramiro

### **0.2. Nombre del proyecto:**

ContractMaker

### **0.3. Descripción breve del proyecto:**

Herramienta a medida para que el diseñador de un estudio de renders pase de la petición
de un cliente a un contrato en PDF, con su presupuesto, firmado y listo para enviar.
Sustituye un proceso manual con plantillas de LibreOffice que hoy lleva 53 minutos por
oferta, sin contar la estimación, y deja pasar errores al cliente.

### **0.4. URL del proyecto:**

No hay despliegue público: es una herramienta local que se ejecuta en el equipo del
diseñador con Docker (ver [1.4](#14-instrucciones-de-instalación)).

### 0.5. URL o archivo comprimido del repositorio

<https://github.com/albertojimenezramiro/contractmaker>

---

## 1. Descripción general del producto

El contrato de producto es el [PRD](docs/prd/prd.md), y el significado de cada término
está en el [glosario](docs/glossary.md).

### **1.1. Objetivo:**

**Para quién.** El diseñador de 3DMagister: una sola persona que vende renders
arquitectónicos y prepara personalmente cada oferta. Es el único usuario; el cliente
solo recibe el PDF.

**Qué problema resuelve.** Hoy cada oferta se monta con plantillas de LibreOffice
siguiendo seis procedimientos escritos. Hay que duplicar filas en la hoja de
presupuesto, combinar correspondencia, pegar a mano un párrafo por cada entregable y
cada documento que debe aportar el cliente, borrar las cláusulas que no aplican y
pegar la firma. Cronometrado con una petición real (línea base del 26/11/2026), lleva
**53 minutos** sin contar la estimación. Los errores llegan al cliente: el contrato
20240024 se envió con la cláusula de urgencias aunque no era urgente.

**Qué introduce el diseñador y qué le devuelve.** El diseñador introduce el cliente y
el proyecto, elige del catálogo los entregables (con una nota) y la documentación que
debe aportar el cliente, marca si es urgente y pone las horas de cada orden de trabajo.
La herramienta calcula importes, recargo, IVA, pagos, plazos y número de contrato, y
devuelve el contrato en PDF, firmado y listo para enviar.

**Qué valor aporta.** Una oferta sin seguir instrucciones, sin copiar fragmentos ni
borrar cláusulas a mano, que refleja exactamente lo acordado. Se mide con dos
métricas: M-1, preparar una oferta en 17,7 minutos o menos (un tercio de la línea
base), y M-2, ningún contrato que haya que retocar fuera de la herramienta
([PRD §8](docs/prd/prd.md#8-métricas-de-éxito)).

### **1.2. Características y funcionalidades principales:**

El MVP se entrega en épicas, en este orden
([backlog](docs/backlog/README.md)):

| Épica | Qué permite | Estado |
|---|---|---|
| I0 · Esqueleto andante | Arrancar la herramienta con el stack decidido, crear un encargo y verlo en la lista | Hecha |
| [E1](docs/backlog/E1-crear-encargo/README.md) · Crear un encargo y elegir lo que incluye | Dar de alta el encargo (cliente, proyecto, fecha de comienzo) con su número de contrato; elegir los entregables con una nota y la documentación que debe aportar el cliente | Hecha (5 historias) |
| [I1](docs/backlog/I1-tests-con-navegador-real/README.md) · Tests con navegador real | Una capa pequeña de tests con un navegador real, para lo que la fixture `User` no puede observar (ADR-0021) | Hecha |
| [E2](docs/backlog/E2-estimar-precio-y-plazo/README.md) · Estimar el precio y el plazo | Estimar cada entregable por órdenes de trabajo; ver importes, subtotal, IVA, total, pagos y plazos calculados, y el desglose | Hecha (4 historias) |
| [E3](docs/backlog/E3-generar-contrato-pdf/README.md) · Generar el contrato en PDF | Generar el contrato completo y firmado, con su presupuesto simplificado; el encargo queda bloqueado al generarlo | Hecha (3 historias) |
| [E5](docs/backlog/E5-corregir-oferta/README.md) · Corregir una oferta ya generada | Volver a poner en preparación un encargo con el PDF generado, corregirlo y regenerar | En `main`, después del corte |
| [E4](docs/backlog/E4-ofertas-urgentes/README.md) · Ofertas urgentes | Recargo del 50 %, cláusula de urgencias y plazo acordado | En `main`, después del corte |
| [E6](docs/backlog/E6-ajustar-lo-negociado/README.md) · Ajustar lo negociado (Should) | Cambiar la tarifa de una orden en un encargo y el plazo de cambios | En `main`, después del corte |

**Alcance para el máster.** Cada funcionalidad imprescindible es una épica, redactada aquí
como historia de usuario. Sus historias del backlog la dividen en partes que se entregan
por separado; la [§5](#5-historias-de-usuario) muestra una de cada épica
imprescindible.

- **Imprescindibles, el flujo principal de punta a punta:**
  - **E1:** como diseñador, quiero dar de alta el encargo y elegir qué incluye, para no
    copiar párrafos de contratos anteriores.
  - **E2:** como diseñador, quiero estimar cada entregable por órdenes de trabajo y que
    los importes, pagos y plazos se calculen solos, para no copiar bloques de filas ni
    recalcular a mano.
  - **E3:** como diseñador, quiero generar el contrato completo y firmado en PDF, para
    enviarlo sin retocarlo fuera de la herramienta.
- **Deseables, si da tiempo: E5 y E4.** En el producto son imprescindibles (Must en el
  PRD), pero el flujo principal funciona sin ellas. Ya están en `main`, después del corte.
- **Fuera del alcance mínimo: E6** (Should en el PRD). También está ya en `main`.

Las tres imprescindibles ya están hechas: la herramienta prepara de principio a fin una
oferta no urgente y genera su PDF firmado. Cada historia se dividió en tickets de una
sesión de trabajo.

Los principios que guían el producto son: «lo que se puede calcular, se calcula», «se
elige, no se redacta» y «el envío es cosa del diseñador».

### **1.3. Diseño y experiencia de usuario:**

Hoy funciona el recorrido de una oferta no urgente: los pasos 1 a 3 y 5 a 7 de la lista
de abajo. La página de inicio muestra la lista de encargos y el formulario para crear uno.
Cada encargo tiene su página, con sus datos, los entregables y su estimación, la
documentación que debe aportar el cliente, los importes, los plazos y la generación del
contrato. Marcar un encargo como urgente (paso 4) y corregir una oferta ya generada
(paso 8) no están en esta rama: llegaron a `main` después del corte, con E4 y E5.

![Página de inicio con tres encargos de ejemplo y el formulario para crear uno](docs/capturas/inicio.png)

![Página de un encargo en preparación: sus datos y un entregable con sus órdenes de trabajo y sus horas](docs/capturas/encargo.png)

![Importes, pagos y plazos del mismo encargo, con el botón para generar el contrato](docs/capturas/desglose.png)

![Encargo con el PDF generado: el aviso y los campos en solo lectura](docs/capturas/generado.png)

![Tres páginas del contrato generado: la primera, el presupuesto y la de la firma de ejemplo](docs/capturas/contrato.png)

La tercera página es el final de las condiciones generales, cuya cláusula «Urgencias» sale
en todos los contratos porque explica el servicio entero (RF-27). La que depende del
encargo es la de las condiciones particulares, y este encargo, que no es urgente, no la
lleva.

El recorrido previsto del diseñador en el MVP
([PRD §5](docs/prd/prd.md#5-alcance-y-no-alcance)) es:

1. Abre la herramienta en el navegador de su equipo y ve la lista de encargos.
2. Crea un encargo con el cliente, el proyecto y, si la sabe, la fecha de comienzo. La
   herramienta le asigna el número de contrato.
3. Elige los entregables del catálogo, cada uno con su nota («Vista de zona de baño»),
   y la documentación que debe aportar el cliente.
4. Marca si es urgente.
5. Estima cada entregable: trae sus órdenes de trabajo habituales, y él quita las que
   sobran, añade otras y pone las horas.
6. Revisa el desglose y los totales, que se recalculan al momento.
7. Genera el contrato en PDF, que queda en su directorio de salida y bloquea el
   encargo.
8. Si el cliente pide un cambio, lo vuelve a poner en preparación, lo corrige y genera
   el PDF de nuevo.

La interfaz es una sola aplicación web local en castellano, pensada para pantalla de
ordenador y para usarse sin instrucciones (RNF-2, RNF-9, RNF-10). Su tema, sus piezas y sus
patrones están en la [guía de interfaz](docs/interfaz.md).

### **1.4. Instrucciones de instalación:**

#### Requisitos

- Linux con Docker.
- `curl`, solo para pasar las comprobaciones (`tests.sh`).

#### Arrancar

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

#### Configuración propia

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
- Con un `disenador.toml` tuyo y sin una `firma.png` que se pueda usar (porque falta,
  no es un PNG válido, es demasiado grande o está en grises de 16 bits), arranca y
  avisa de que no se podrá generar el PDF hasta arreglarlo y reiniciar: nunca usa la
  firma de ejemplo.
- Los decimales se escriben con punto (`22.50`).
- Los ficheros se leen al arrancar: si los cambias, para la herramienta y vuelve a
  arrancarla.
- Si un fichero tiene un error, no arranca y dice cuál es, en qué línea si la sabe y qué
  pasa.
- El directorio se monta en solo lectura. Un enlace simbólico que apunte fuera de él no
  funciona.

#### Modo de demostración

Si la imagen se arranca sin `CONTRACTMAKER_DATA_DIR`, los encargos se guardan dentro del
contenedor y **se pierden al pararlo**; la página de inicio lo avisa. Los PDF generados
tampoco salen del contenedor, así que para probar el contrato usa `./start.sh`. `start.sh`
siempre pasa los directorios de datos y de salida.

```sh
docker build --tag contractmaker .
docker run --rm --publish 127.0.0.1:8080:8080 contractmaker
```

#### Comprobaciones

```sh
./tests.sh
```

Construye la imagen de test y pasa, dentro del contenedor, el lint y el formato con Ruff
y los tests de los tres niveles (`tests/domain`, `tests/integration` y `tests/ui`) con
un informe de cobertura. Después arranca la imagen de producción, comprueba que
responde y que no lleva el catálogo de estados ni Playwright. Lo mismo se ejecuta en
GitHub Actions en cada push y cada pull request.

Para pasar solo una parte de los tests, se añade la ruta: `./tests.sh tests/domain`.

En un *worktree* de git, las imágenes llevan una etiqueta propia
(`contractmaker:test-<directorio>-<número>`), así que se pueden pasar las comprobaciones de
varias ramas a la vez.

Los scripts borran solos las imágenes que ya no sirven: al construir una, la anterior del
mismo directorio y las de los *worktrees* que ya no existen. Para hacerlo sin construir nada:

```sh
(. ./docker-build.sh && remove_stale_images .)
```

#### Tests con navegador real

```sh
./tests-browser.sh
```

Construye una imagen con Playwright y su Chromium (más de 1 GB; la primera vez tarda unos
tres minutos) y pasa dentro de ella los tests de `tests/browser`: los que solo un
navegador real puede comprobar, como el doble clic, la ventana de 1366 × 768 o el navegador
en inglés (ADR-0021). `./tests.sh` no los ejecuta. GitHub Actions ejecuta los dos scripts
en cada push y cada pull request, cada uno en su trabajo. Para pasar solo un test se añade
el filtro de pytest: `./tests-browser.sh -k keyboard`.

#### Catálogo de estados

```sh
./components.sh
```

Arranca en <http://localhost:8081> el catálogo de estados: cada componente de la interfaz
en cada uno de sus estados, con datos fijos de ejemplo y el tema de la
[guía de interfaz](docs/interfaz.md). No toca los encargos del diseñador y solo se puede
abrir desde el propio equipo. Sirve para revisar a mano cómo se ve la interfaz (guía de
interfaz, §7). Para pararlo, pulsa Ctrl+C.

#### Entorno del editor (opcional)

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

---

## 2. Arquitectura del Sistema

Las decisiones están en el [mapa de decisiones](docs/architecture/decisions.md), cada
una con su ADR en [docs/architecture/adr/](docs/architecture/adr/).

### **2.1. Diagrama de arquitectura:**

Diagrama C4 de contenedores ([c4.md](docs/architecture/c4.md)):

```mermaid
flowchart LR
  disenador["Diseñador de 3DMagister"]

  subgraph equipo["Equipo del diseñador"]
    navegador["Navegador<br/><i>del equipo · ADR-0002</i>"]
    subgraph sistema["ContractMaker"]
      app["Aplicación web local<br/><i>Python 3.14 · NiceGUI, un solo proceso, en imagen Docker · ADR-0001, ADR-0002, ADR-0003, ADR-0004</i>"]
    end
    bd[("Base de datos de encargos<br/><i>SQLite, fichero en el directorio de datos · ADR-0016, ADR-0015</i>")]
    directorios[("Directorios del equipo<br/><i>PDF de salida, configuración · ADR-0001, ADR-0015</i>")]
  end

  disenador -->|"usa"| navegador
  navegador -->|"HTTP, solo 127.0.0.1"| app
  app -->|"sqlite3, una transacción por cambio"| bd
  app -->|"lee la configuración y escribe los PDF"| directorios
```

**Patrón:** monolito modular en un solo proceso, con la interfaz dirigida desde el
servidor y tres capas: interfaz, dominio y persistencia. El dominio no depende de las
otras dos ([ADR-0003](docs/architecture/adr/0003-proceso-unico-capas.md)); un test
lo comprueba en cada ejecución.

**Por qué:** un solo usuario, unos 500 encargos y una sola persona desarrollando con
plazo. Una aplicación web local en un solo proceso es lo más rápido de construir, y
evita instalar librerías gráficas en el equipo
([ADR-0002](docs/architecture/adr/0002-web-local.md)). Con el dominio aislado, los
cálculos y el contrato se prueban sin la interfaz.

**Beneficios:**

- una sola base de código y un solo lenguaje;
- los cálculos se prueban sin navegador;
- si algún día hace falta una API, se monta sobre el dominio sin rehacerlo;
- las vistas se construyen con componentes reutilizables.

**Sacrificios:**

- la interfaz queda ligada a NiceGUI: cambiar de framework obliga a rehacer esa capa,
  aunque no el dominio ni la persistencia;
- no escala a varios usuarios ni a un servidor compartido, porque no se pide;
- mantener separadas las capas exige disciplina, porque NiceGUI permite mezclarlas.

**Stack:**

| Pieza | Tecnología | ADR |
|---|---|---|
| Lenguaje e interfaz | Python 3.14 con NiceGUI 4.1 | [ADR-0004](docs/architecture/adr/0004-python-nicegui.md) |
| Tema de la interfaz | Un tema único y un catálogo de estados de los componentes, según la [guía de interfaz](docs/interfaz.md) | [ADR-0017](docs/architecture/adr/0017-tema-y-catalogo-de-estados.md) |
| Persistencia | SQLite con el módulo `sqlite3`, detrás de un repositorio; fechas como texto ISO y claves foráneas comprobadas | [ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md), [ADR-0019](docs/architecture/adr/0019-fechas-como-texto-iso.md), [ADR-0022](docs/architecture/adr/0022-claves-foraneas-comprobadas.md) |
| Importes | `Decimal`, guardado como texto; redondeo solo en el módulo de cálculo | [ADR-0012](docs/architecture/adr/0012-decimal-y-texto-en-sqlite.md) |
| Configuración y catálogos | Ficheros TOML | [ADR-0009](docs/architecture/adr/0009-configuracion-en-toml.md) |
| Empaquetado | Imagen Docker, arrancada con `start.sh` | [ADR-0001](docs/architecture/adr/0001-docker-local.md), [ADR-0015](docs/architecture/adr/0015-script-de-arranque-aviso-directorio-de-red.md) |
| PDF del contrato | Plantilla Jinja2 3.1, convertida a PDF con WeasyPrint 70 | [ADR-0023](docs/architecture/adr/0023-pdf-con-jinja2-y-weasyprint.md) |
| Tests y calidad | pytest en tres niveles y una capa pequeña con navegador real (Playwright 1.66), Ruff | [ADR-0010](docs/architecture/adr/0010-tests-en-tres-niveles-sin-navegador.md), [ADR-0020](docs/architecture/adr/0020-nivel-y-valores-de-los-tests.md), [ADR-0021](docs/architecture/adr/0021-tests-con-navegador-real.md), [ADR-0011](docs/architecture/adr/0011-integracion-continua-github-actions.md) |
| Integración continua | GitHub Actions, con dos trabajos: las comprobaciones de `tests.sh` y los tests con navegador | [ADR-0011](docs/architecture/adr/0011-integracion-continua-github-actions.md), [ADR-0021](docs/architecture/adr/0021-tests-con-navegador-real.md) |

### **2.2. Descripción de componentes principales:**

| Componente | Dónde | Qué hace |
|---|---|---|
| Interfaz | `contractmaker/ui/` | Páginas y componentes de NiceGUI, cada uno una clase reutilizable: la lista y el formulario de nuevo encargo, y en la página del encargo sus datos, los entregables con su estimación, la documentación, los importes, los plazos y la generación del contrato. Un tema único, el de la [guía de interfaz](docs/interfaz.md) (ADR-0017). Se ejecuta en el servidor; el navegador solo muestra |
| Encargos abiertos | `contractmaker/open_jobs.py` | Entre la interfaz y el repositorio: una única instancia de cada encargo, para que dos pestañas no se pisen (§4.2). Genera el contrato en el orden de ADR-0023: compone el PDF, lo deja en el directorio de salida y guarda el encargo bloqueado; si algo falla, el encargo sigue en preparación |
| Dominio | `contractmaker/domain/` | El encargo y sus reglas, y lo que pone en su contrato y qué le impide generarse; los cálculos con `Decimal` (importes, pagos, plazos, número de contrato, fechas en hora de España), los formatos en castellano, el catálogo y el diseñador. Define el repositorio como interfaz (§4.3). No importa nada de la interfaz ni de la persistencia |
| Persistencia | `contractmaker/persistence/` | El repositorio en SQLite, con el esquema versionado por migraciones, una copia de seguridad antes de cada migración y las claves foráneas comprobadas (ADR-0022); cada cambio se confirma en disco para que sobreviva a un apagón, y un fallo al guardar llega a la interfaz como un error del dominio (ADR-0018). Una versión en memoria para los tests |
| Contrato en PDF | `contractmaker/contract_pdf/` | Pone los datos del contrato en su plantilla Jinja2, con su CSS, el logo y la firma, y la convierte en PDF con WeasyPrint (ADR-0023) |
| Directorio de salida | `contractmaker/contract_folder.py` | Deja el PDF de cada contrato como «<número> - <cliente>.pdf» y borra el anterior si cambió el nombre (RF-23) |
| Configuración | `contractmaker/configuration/` | Lee los datos del diseñador y los catálogos de ficheros TOML, y comprueba la firma; si falta alguno, usa el de ejemplo y avisa |
| Arranque | `main.py`, `start.sh`, `Dockerfile` | `start.sh` construye la imagen y la arranca con los directorios del equipo montados; `main.py` comprueba la configuración y la base de datos antes de abrir el puerto |

### **2.3. Descripción de alto nivel del proyecto y estructura de ficheros**

La estructura sigue las capas de ADR-0003, y los tests siguen los niveles de ADR-0010:

```text
contractmaker/          Código de la aplicación
├── ui/                 Interfaz (NiceGUI)
├── domain/             Dominio: no depende de las otras capas
├── persistence/        SQLite, migraciones y repositorio en memoria
├── configuration/      Lectura de los ficheros TOML y comprobación de la firma
├── contract_pdf/       Plantilla Jinja2, estilos y logo del contrato en PDF
├── contract_folder.py  Directorio de salida, donde quedan los PDF
└── open_jobs.py        Encargos abiertos, entre la interfaz y el repositorio
tests/
├── domain/             Reglas y cálculos, sin interfaz ni base de datos
├── integration/        Repositorio, migraciones, PDF, configuración, arranque y scripts
├── ui/                 Interfaz con el simulador de NiceGUI, sin navegador
└── browser/            Unos pocos tests con un navegador real (Playwright), aparte de tests.sh
dev/                    Catálogo de estados de la interfaz (components.sh), fuera de la imagen de producción
config-sample/          Datos del diseñador, firma y catálogos de ejemplo
docs/
├── prd/                PRD, hallazgos y mediciones de la línea base
├── architecture/       Mapa de decisiones, ADR, C4 y hallazgos
├── backlog/            Épicas, historias, criterios y tickets
├── capturas/           Capturas de pantalla de la herramienta
├── definition-of-done.md  Definición de terminado de los tickets
├── flujo actual/       Proceso manual que sustituye la herramienta: plantillas y ejemplos; los tests comparan el contrato con ellos
├── glossary.md         Glosario: qué significa cada término y cómo se llama en código
├── interfaz.md         Guía de interfaz: tema, piezas, patrones y tono
├── prompts.md          Registro completo de los prompts de todas las sesiones
└── vision.md           Visión de partida: notas sueltas, no se edita
openspec/               Cambios de OpenSpec (uno por ticket en I0 e I1 y uno por historia desde E1) y sus specs
harness/                Copia de consulta de los plugins del arnés de IA
.claude/
├── agents/             Subagente code-reviewer (revisión adversarial del código)
└── skills/             Skills adversarial-review y spec-deltas, y enlaces a las de OpenSpec
.agents/skills/         Skills de OpenSpec, instaladas en el proyecto
.github/workflows/      Integración continua: ci.yml ejecuta tests.sh y tests-browser.sh
main.py, start.sh, tests.sh, tests-browser.sh, components.sh, docker-build.sh,
Dockerfile, pyproject.toml, requirements*.txt
```

### **2.4. Infraestructura y despliegue**

No hay servidor ni nube: la herramienta se ejecuta en el equipo del diseñador, en un
contenedor Docker ([ADR-0001](docs/architecture/adr/0001-docker-local.md)). «Desplegar»
una versión nueva es traer `main` y volver a lanzar `./start.sh`, que reconstruye la
imagen. Los datos viven fuera del contenedor, en directorios del equipo, así que
sobreviven a cada reconstrucción, y la base de datos migra sola al arrancar.

```mermaid
flowchart LR
  subgraph dev["Desarrollo"]
    rama["Rama corta<br/><i>una por historia: un cambio de OpenSpec, con un grupo de tareas por ticket</i>"]
    local["./tests.sh y ./tests-browser.sh<br/><i>en Docker</i>"]
  end
  subgraph gh["GitHub"]
    pr["Pull request"]
    ci["GitHub Actions<br/><i>los mismos ./tests.sh y ./tests-browser.sh</i>"]
    main["main"]
  end
  subgraph equipo["Equipo del diseñador"]
    clon["git pull"]
    start["./start.sh<br/><i>construye la imagen y la arranca</i>"]
    app["ContractMaker<br/><i>http://localhost:8080</i>"]
  end
  rama --> local --> pr --> ci -->|"en verde, sin aplastar commits"| main --> clon --> start --> app
```

Cada cambio va en una rama corta que vuelve a `main` por pull request. La integración
continua ejecuta lo mismo que en local: `./tests.sh` (lint, formato, tests y una prueba
de humo de la imagen de producción) y `./tests-browser.sh` (los tests con navegador real),
cada uno en su trabajo, y el PR solo se fusiona en verde y sin aplastar commits.

### **2.5. Seguridad**

Es una herramienta privada de un solo usuario, sin cuentas ni datos de terceros más
allá del nombre del cliente. Las prácticas se centran en que nadie más pueda abrirla y
en no publicar datos personales:

- **Solo desde el propio equipo:** el puerto se publica solo en `127.0.0.1`, y la
  aplicación rechaza con `400` cualquier petición cuya cabecera `Host` no sea
  `localhost` ni `127.0.0.1`, también en el WebSocket
  ([ADR-0013](docs/architecture/adr/0013-sin-acceso-desde-internet-filtro-host-en-tests.md),
  RNF-8). La prueba de humo lo comprueba en cada ejecución, y se comprobó a mano desde
  un móvil, con wifi y con datos.
- **Sin privilegios en el contenedor:** con `start.sh`, se ejecuta con el usuario del
  equipo, no como root, y sin permiso de escritura sobre el código de la imagen. El modo
  de demostración, con `docker run` directo, se ejecuta como root.
- **Configuración en solo lectura:** el directorio de configuración propia se monta con
  `:ro`.
- **El contrato no lee nada de fuera:** los datos del encargo entran escapados en la
  plantilla, así que un nombre de cliente con etiquetas HTML no cambia el texto del
  contrato. Además, al componer el PDF solo se leen los ficheros de su paquete y la firma:
  cualquier otra dirección, del equipo o de la red, detiene la generación
  ([ADR-0023](docs/architecture/adr/0023-pdf-con-jinja2-y-weasyprint.md)). Lo comprueban
  tests de integración.
- **El PDF se queda en el directorio de salida:** el nombre del fichero empieza por el
  número de contrato y lleva el cliente sin barras ni los caracteres que algún sistema no
  admite, así que ningún nombre de cliente puede escribir fuera de él (RF-23).
- **Sin datos personales en el repositorio:** la firma, el IBAN y el email reales del
  diseñador nunca entran en el repositorio; solo los de ejemplo, en `config-sample/`.
  Con una configuración propia sin firma, la herramienta no usa nunca la de ejemplo.

### **2.6. Tests**

1287 tests en tres niveles (360 de dominio, 499 de integración y 428 de interfaz), que se
ejecutan en unos 6 minutos y medio dentro de Docker, con un 99 % de cobertura de líneas
([ADR-0010](docs/architecture/adr/0010-tests-en-tres-niveles-sin-navegador.md),
[ADR-0020](docs/architecture/adr/0020-nivel-y-valores-de-los-tests.md)): solo quedan sin
cubrir tres líneas de la estimación en la interfaz. Aparte, `./tests-browser.sh` pasa 23
tests con un navegador real, para lo que la fixture `User` de NiceGUI no puede observar: un
doble clic, un valor que llega después del clic, el teclado o el scroll horizontal a
1366×768 ([ADR-0021](docs/architecture/adr/0021-tests-con-navegador-real.md)). Cada test
cita en su nombre o en su docstring el RF o el RNF que prueba, o el ADR si es técnico.
Algunos ejemplos:

- **Dominio:** el importe de una orden redondea el medio céntimo hacia arriba y no al
  par; construir una cantidad desde un `float` es un error; el número de contrato
  sigue la serie sin reiniciarse al cambiar de año (RF-2); los encargos de referencia dan
  el importe de cada entregable de su contrato real.
- **Integración:** un encargo guardado sobrevive a matar el proceso con `SIGKILL`
  (RNF-7); una migración que falla deja la base de datos como estaba; un `Host` ajeno
  recibe `400`; el contrato no lee nada fuera de su paquete; una firma en grises de 16
  bits se avisa y no se usa.
- **Interfaz:** un encargo creado abre su página y está en la lista al volver; dos usuarios
  a la vez reciben números consecutivos distintos. Cada épica termina con un test de su
  recorrido, con la base de datos SQLite real: el de E3 va de la página de inicio al PDF
  firmado en el directorio de salida y comprueba su presupuesto fila a fila.
- **Con navegador:** un doble clic en «Quitar» solo quita un entregable; las horas escritas
  justo antes de generar entran en el contrato; ni el ratón ni el teclado cambian un
  encargo con el PDF generado.
- **Arquitectura y reglas del proyecto:** el dominio no importa nada de la interfaz, la
  persistencia, NiceGUI ni `sqlite3` (ADR-0003); la interfaz no importa la persistencia;
  cada test cita lo que prueba; solo entran datos de ejemplo del diseñador; cada
  dependencia va con versión exacta.

Al terminar cada ticket pasa una **revisión adversarial** por un agente sin el contexto
de la conversación, que hace *mutation testing*: introduce fallos a propósito y comprueba
si los tests los detectan. En I0-T2 sobrevivieron 5 de los 9 mutantes (dos de ellos porque
`start.sh` no tenía tests), y de ahí salieron tests nuevos, como aplicar varias
migraciones seguidas o comprobar lo que `start.sh` le pasa a Docker
([informe](openspec/changes/archive/2026-12-11-i0-t2-config-persistence/reports/2026-12-10-adversarial-review.md)).
En E3-H1.T7 sobrevivieron 6 de 10, porque ningún test comprobaba qué muestra un encargo
bloqueado, y uno solo lo mató un test con navegador
([informe](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/reports/2026-12-23-adversarial-review-E3-H1.T7.md)).

**Para la entrega final.** Para probar la herramienta en local con datos, llegarán un
`.env.example` con las tres variables de entorno y unos encargos de ejemplo.

---

## 3. Modelo de Datos

### **3.1. Diagrama del modelo de datos:**

```mermaid
erDiagram
    Job ||--o{ Deliverable : "tiene"
    Job ||--o{ RequiredDocument : "pide al cliente"
    Job ||--o{ WorkOrder : "fija la descripción y la tarifa de"
    Deliverable ||--o{ EstimateLine : "se estima con"
    WorkOrder ||--o{ EstimateLine : "se usa en"

    Job {
        integer contract_number PK "año de creación + correlativo de 4 cifras; no editable"
        text client_name "opcional"
        text project_name "opcional"
        date start_date "opcional; solo fechas que existen"
        enum status "draft | pdf_generated"
        boolean is_rush "E4"
        integer manual_turnaround_days "opcional; solo si es urgente (E4)"
        integer manual_revision_days "opcional; solo si no es urgente (E6)"
        date last_pdf_date "opcional; fecha de contrato del último PDF"
        text last_pdf_file_name "opcional; va siempre con su fecha"
    }
    Deliverable {
        integer id PK "da el orden en que se añadieron; cambia en cada guardado"
        integer contract_number FK
        text short_name "copiado del tipo de entregable"
        text description "copiado del tipo de entregable"
        text note "opcional; hasta 140 caracteres"
    }
    RequiredDocument {
        integer id PK "desempata las posiciones iguales; cambia en cada guardado"
        integer contract_number FK
        text description "copiado del catálogo; una vez por encargo"
        integer catalog_position "orden del catálogo al añadirse"
    }
    WorkOrder {
        integer contract_number PK,FK
        text code PK "p. ej. 140-110"
        text description "fijada al entrar en el encargo"
        decimal rate "€/h, 2 decimales; negociable (E6)"
        integer position "lugar en el catálogo; se pone al día al añadir un entregable con esa orden"
    }
    EstimateLine {
        integer deliverable_id PK,FK
        integer contract_number FK "el del encargo de su entregable"
        text code PK,FK "orden fijada en el mismo encargo"
        decimal hours "2 decimales, no negativas"
    }
```

Modelo lógico del MVP. Los nombres son los del glosario («En código»), salvo
`manual_turnaround_days` y `manual_revision_days`, que son una propuesta: los fijarán los
cambios de E4 y E6. Hoy están implementados `Job`, con el número, el cliente, el proyecto,
el estado (versión 1 del esquema) y la fecha de comienzo (versión 2), `Deliverable`
(versión 3), `RequiredDocument` (versión 4) y, en la versión 5, `WorkOrder` (la tabla
`job_work_orders`, que guarda la orden tal como quedó fijada en el encargo, con su
descripción, su tarifa y su lugar en el catálogo) y `EstimateLine` (la tabla
`estimate_lines`); en la versión 6, `Job` guarda la fecha y el nombre del fichero de su
último PDF. Al guardar un encargo se borran sus líneas, sus entregables, sus órdenes
fijadas y su documentación requerida y se insertan los actuales en orden: por eso el `id`
de `Deliverable` da también el orden en que se añadieron (RF-9), y el de `RequiredDocument`,
el orden entre dos documentos con la misma posición en el catálogo (RF-12). Los dos cambian
en cada guardado, y nada fuera de la persistencia los usa; las líneas de un entregable se
escriben con el `id` que acaba de recibir. Las claves foráneas entre tablas se comprueban,
y los hijos se borran antes que sus padres
([ADR-0022](docs/architecture/adr/0022-claves-foraneas-comprobadas.md)). El resto lo añade
cada cambio de OpenSpec con su migración, que también decide los nombres de tabla, los
tipos de SQLite (las horas y las tarifas, como texto, y las fechas, como texto ISO
([ADR-0019](docs/architecture/adr/0019-fechas-como-texto-iso.md))) y cómo se aplica cada restricción
([ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).
Ningún importe, total ni plazo calculado se guarda: los calcula el dominio. El catálogo
y los datos del diseñador no están en la base de datos: se leen de ficheros TOML
([ADR-0009](docs/architecture/adr/0009-configuracion-en-toml.md)). Por eso el modelo no
tiene claves foráneas hacia el catálogo, sino copias de sus textos (RF-39). En el código,
`RequiredDocument` es la documentación que pide un encargo, y el tipo del catálogo del que
se copia es `RequiredDocumentType`, como `Deliverable` y `DeliverableType`.

### **3.2. Descripción de entidades principales:**

| Entidad | Qué es | Claves y restricciones | Requisitos |
|---|---|---|---|
| `Job` (encargo) | Lo que se registra para preparar una oferta | PK `contract_number`, que no se edita y continúa la serie sin reiniciarse al cambiar de año. Cliente, proyecto y fecha de comienzo pueden quedar vacíos | RF-1, RF-2, RF-43, RF-40, RF-13, RF-20, RF-38, RF-5, RF-29, RF-23 |
| `Deliverable` (entregable) | Un producto concreto del encargo | PK `id`, que da el orden en que se añadieron, cambia en cada guardado y no se usa fuera de la persistencia; FK al encargo (1:N). Guarda una copia de los textos del tipo de entregable, no una referencia; el mismo tipo puede repetirse | RF-9, RF-10, RF-11, RF-39 |
| `RequiredDocument` (documentación requerida) | Lo que el cliente debe aportar | PK `id`, que cambia en cada guardado y no se usa fuera de la persistencia; FK al encargo (1:N). Guarda una copia de la descripción del tipo de documentación, que va una vez por encargo, y su posición en el catálogo, que da el orden | RF-12, RF-39 |
| `WorkOrder` (orden de trabajo fijada en el encargo; tabla `job_work_orders`) | La descripción, la tarifa y el lugar en el catálogo de una orden, tal como quedaron al entrar en el encargo | PK compuesta (encargo, código); FK al encargo. Existe mientras la orden esté en algún entregable del encargo | RF-39, RF-16, RF-41 |
| `EstimateLine` (línea de estimación) | Las horas de una orden en un entregable | PK compuesta (entregable, código). FK al entregable y FK compuesta (encargo, código) a `WorkOrder`, con su índice; el encargo es el de su entregable, y lo cumple el repositorio al guardar, no el esquema. Una orden no se repite en un mismo entregable | RF-14, RF-42 |

**Atributos.** Tipos lógicos; los de SQLite los decide cada migración.

`Job`

| Atributo | Tipo | Vacío | Restricciones | Descripción |
|---|---|---|---|---|
| `contract_number` | entero | no | PK, único; año de creación + correlativo de 4 cifras; no se edita | Número de contrato (RF-2) |
| `client_name` | texto | sí | solo espacios cuenta como vacío | Cliente (RF-1) |
| `project_name` | texto | sí | solo espacios cuenta como vacío | Proyecto (RF-1) |
| `start_date` | fecha | sí | solo fechas que existen | Fecha de comienzo (RF-43) |
| `status` | enumerado | no | `draft` o `pdf_generated`; nace en `draft`; en `pdf_generated` no se cambia nada | Estado (RF-40) |
| `is_rush` | booleano | no | por defecto, no | Urgente (RF-13, E4) |
| `manual_turnaround_days` | entero | sí | solo si es urgente | Plazo de realización a mano (RF-38, E4) |
| `manual_revision_days` | entero | sí | solo si no es urgente | Plazo de cambios a mano (RF-20, E6) |
| `last_pdf_date` | fecha | sí | la pone la generación del PDF; no vacía en `pdf_generated` | Fecha del último PDF, que es la de su contrato (RF-5, RF-29) |
| `last_pdf_file_name` | texto | sí | va siempre con `last_pdf_date` | Nombre del fichero del último PDF (RF-23) |

`Deliverable`

| Atributo | Tipo | Vacío | Restricciones | Descripción |
|---|---|---|---|---|
| `id` | entero | no | PK; crece en el orden en que se añadieron; cambia en cada guardado | Identificador, solo para la persistencia (RF-9) |
| `contract_number` | entero | no | FK → `Job` | Su encargo |
| `short_name` | texto | no | copia del catálogo | Nombre corto del tipo de entregable |
| `description` | texto | no | copia del catálogo | Descripción del tipo de entregable |
| `note` | texto | sí | hasta 140 caracteres | Nota que lo distingue (RF-10) |

`RequiredDocument`

| Atributo | Tipo | Vacío | Restricciones | Descripción |
|---|---|---|---|---|
| `id` | entero | no | PK; entre posiciones iguales, crece en el orden en que se añadieron; cambia en cada guardado | Identificador, solo para la persistencia |
| `contract_number` | entero | no | FK → `Job` | Su encargo |
| `description` | texto | no | copia del catálogo; cada descripción, una vez por encargo | Qué debe aportar el cliente |
| `catalog_position` | entero | no | — | Orden en el catálogo al añadirse (RF-12) |

`WorkOrder` (tabla `job_work_orders`)

| Atributo | Tipo | Vacío | Restricciones | Descripción |
|---|---|---|---|---|
| `contract_number` | entero | no | PK (con `code`), FK → `Job` | Su encargo |
| `code` | texto | no | PK (con `contract_number`) | Código de la orden, p. ej. 140-110 |
| `description` | texto | no | copia del catálogo al entrar en el encargo | Descripción de la orden |
| `rate` | decimal | no | €/h, 2 decimales | Tarifa, negociable (RF-16, E6) |
| `position` | entero | no | — | Lugar entre todas las órdenes del catálogo, que da el orden de las de un entregable (RF-41). Se pone al día al añadir un entregable con esa orden |

`EstimateLine`

| Atributo | Tipo | Vacío | Restricciones | Descripción |
|---|---|---|---|---|
| `deliverable_id` | entero | no | PK (con `code`), FK → `Deliverable` | Su entregable |
| `contract_number` | entero | no | FK (con `code`) → `WorkOrder`; el del encargo de su entregable | Su encargo |
| `code` | texto | no | PK (con `deliverable_id`), FK (con `contract_number`) → `WorkOrder` | La orden |
| `hours` | decimal | no | 2 decimales, no negativas | Horas estimadas (RF-14) |

---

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
interfaces internas por las que pasa todo. Este es su estado al terminar E3.

### 4.1. Superficie HTTP

| Ruta | Qué devuelve |
|---|---|
| `GET /` | La página de inicio: el formulario para crear un encargo y la lista de encargos |
| `GET /encargo/{número}` | La página de un encargo: sus datos, sus entregables con su estimación, la documentación, los importes y los plazos, que se guardan al cambiarlos, y el botón para generar el contrato. Con el PDF generado, todo se ve en solo lectura. Si no hay ningún encargo con ese número, lo dice, con el enlace a la lista |
| Cualquiera, con una cabecera `Host` distinta de `localhost` o `127.0.0.1` | `400`: la herramienta solo se abre desde el propio equipo ([ADR-0013](docs/architecture/adr/0013-sin-acceso-desde-internet-filtro-host-en-tests.md), RNF-8) |

El PDF no se descarga por HTTP: queda en el directorio de salida del equipo (§4.4).

### 4.2. De la interfaz al dominio: `OpenJobs`

Los componentes de la interfaz solo hablan con `OpenJobs`
([open_jobs.py](contractmaker/open_jobs.py)). Mantiene una única instancia de cada
encargo abierto, así que un cambio hecho en una pestaña del navegador no pisa el de
otra ([ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).
Recibe en su constructor el repositorio, el reloj, la función que compone el PDF, el
directorio de salida y los datos del diseñador.

| Operación | Qué hace | Requisito |
|---|---|---|
| `create(client_name, project_name, start_date) -> Job` | Crea el encargo con sus tres datos y el siguiente número de contrato, con el año de España | RF-1, RF-2, RF-43 |
| `get(contract_number) -> Job` | Devuelve el encargo abierto, o lo carga | RF-7 |
| `save(job)` | Guarda el encargo entero en una transacción; `JobNotSavedError` si no se puede escribir ([ADR-0018](docs/architecture/adr/0018-fallo-al-guardar-error-del-dominio.md)) | RF-4 |
| `changes_of(job) -> int` | Cuántas veces ha cambiado el encargo, para que una página sepa si otra pestaña lo ha cambiado después de dibujarla | ADR-0016 |
| `contract_obstacles(job) -> tuple[ContractObstacle, ...]` | Lo que impide hoy generar el contrato: lo que le falta al encargo y, detrás, lo que le falta al diseñador, como la firma | RF-22, RF-30 |
| `generate_contract(job) -> str` | Deja el PDF en el directorio de salida, bloquea el encargo y lo guarda, en ese orden ([ADR-0023](docs/architecture/adr/0023-pdf-con-jinja2-y-weasyprint.md)). Si falla un paso, el encargo sigue en preparación con el PDF que tenía. Devuelve el nombre del fichero | RF-23, RF-40 |
| `list_jobs() -> list[Job]` | Todos los encargos, del número más alto al más bajo | RF-5 |

### 4.3. Del dominio a la persistencia: `JobRepository`

El dominio define el repositorio como un `Protocol`
([repository.py](contractmaker/domain/repository.py)) y la persistencia lo implementa
con SQLite (`SqliteJobRepository`). Para los tests hay una versión en memoria
([ADR-0005](docs/architecture/adr/0005-sqlite-repositorio.md) y sucesores).

| Operación | Contrato |
|---|---|
| `add(job)` | Guarda un encargo nuevo; `DuplicateJobError` si el número ya existe y `JobNotSavedError` si no puede escribir |
| `save(job)` | Guarda el encargo entero, en una sola transacción; `JobNotSavedError` si no puede escribir |
| `get(contract_number) -> Job` | El encargo con ese número; `KeyError` si no existe. Cada lectura da un objeto nuevo |
| `list_jobs() -> list[Job]` | Todos los encargos, del número más alto al más bajo |
| `last_contract_number() -> ContractNumber \| None` | El último número de la serie de RF-2, o `None` si no hay encargos |

### 4.4. Del servicio al directorio de salida: `ContractStore`

`OpenJobs` define dónde se deja el PDF como un `Protocol`
([open_jobs.py](contractmaker/open_jobs.py)), que implementa `ContractFolder`
([contract_folder.py](contractmaker/contract_folder.py)).

| Operación | Contrato | Requisito |
|---|---|---|
| `save(number, file_name, pdf, previous_file_name)` | Deja el PDF con ese nombre, entero y nunca a medio escribir, en lugar del que hubiera, y borra el anterior del encargo si tenía otro nombre; `ContractNotSavedError` si falla algún paso | RF-23 |

---

## 5. Historias de Usuario

E1, E2 y E3 tienen doce historias, cada una con sus criterios de aceptación en
DADO/CUANDO/ENTONCES ([E1](docs/backlog/E1-crear-encargo/README.md),
[E2](docs/backlog/E2-estimar-precio-y-plazo/README.md),
[E3](docs/backlog/E3-generar-contrato-pdf/README.md)). Las escribieron las skills
`draft-stories` y `write-acceptance-criteria` del arnés, con una plantilla común y
revisadas una a una ([prompts.md §5](prompts.md#5-historias-de-usuario)). Estas son tres,
una por épica, que siguen el flujo principal: crear el encargo, estimarlo y generar su
contrato, con algunos de sus criterios. En los ejemplos, el número de contrato es el año
de creación seguido de un correlativo que continúa la serie anterior, que termina en el
20240024 (RF-2): por eso el primer encargo de 2026 recibe el 20260025.

**Historia de Usuario 1**

**[E1-1 · Crear un encargo](docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md)**
(JTBD-1 · RF-1, RF-2, RF-4, RF-43 · RNF-7; 13 criterios)

> **Como** diseñador que acaba de recibir la petición de un cliente, **quiero** dar de
> alta el encargo con lo que ya sé de él (el cliente, el proyecto, la fecha de comienzo
> si la tengo) y saber qué número de contrato le corresponde, **para** empezar a
> preparar la oferta cuanto antes.

**CA-3 — Se puede crear solo con el cliente** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador crea un encargo solo con el cliente «Interiorismos García» \
**ENTONCES** el encargo se crea con el número 20260025, sin proyecto ni fecha de comienzo \
**Y** aparece en la lista de encargos

**CA-7 — El correlativo no se reinicia al cambiar de año** \
**DADO** que existen los encargos 20260031 y 20260032 \
**CUANDO** el diseñador crea un encargo en 2027 \
**ENTONCES** le corresponde el 20270033

**CA-9 — El encargo se conserva aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador acaba de crear el encargo 20260025 de «Interiorismos García», con el proyecto «Reforma para baño estrecho» y la fecha 05/02/2027, y no ha hecho nada más \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el encargo 20260025 sigue en la lista de encargos, con ese cliente y ese proyecto \
**Y** conserva la fecha de comienzo 05/02/2027

**Historia de Usuario 2**

**[E2-H1 · Estimar las órdenes habituales de un entregable](docs/backlog/E2-estimar-precio-y-plazo/E2-H1-estimar-las-ordenes-habituales-de-un-entregable.md)**
(JTBD-3 · RF-41, RF-14, RF-15, RF-17, RF-21, RF-35; 14 criterios)

> **Como** diseñador que acaba de añadir un entregable al encargo, **quiero** que traiga
> sus órdenes habituales y poner las horas de cada una, **para** que de mis horas salga
> el precio de ese entregable sin copiar filas ni fórmulas.

**CA-1 — Un entregable nuevo trae las órdenes habituales de su tipo, sin horas** \
**DADO** que el encargo 20260031 no tiene entregables \
**CUANDO** el diseñador le añade un entregable de tipo «Perspectiva peatonal interior» \
**ENTONCES** el entregable muestra las órdenes de la 140-100 «Render - Dirección creativa» a la 140-111 «Render – Postproducción y generación de entregables», en el orden del catálogo y sin horas \
**Y** cada orden y el entregable tienen un importe de 0,00 €

**CA-6 — El importe del entregable suma los importes ya redondeados** \
**DADO** que en el fichero del catálogo la 140-100 y la 140-102 tienen una tarifa de 22,50 €/h, y se ha reiniciado la herramienta \
**CUANDO** el diseñador escribe 0,33 horas en cada una, en un entregable nuevo \
**ENTONCES** el entregable muestra 14,86 €, y no 14,85 €

**CA-8 — Solo se aceptan horas no negativas, con coma y hasta 2 decimales** \
**DADO** que la 140-110 de un entregable del encargo 20260031 tiene 8 horas \
**CUANDO** el diseñador escribe en ella `0,333`, `-1`, `abc` o `0.5` \
**ENTONCES** ve un error en el campo, en castellano, y la orden conserva sus 8 horas y sus 56,00 €

**Historia de Usuario 3**

**[E3-H1 · Generar el contrato de un encargo](docs/backlog/E3-generar-contrato-pdf/E3-H1-generar-el-contrato-de-un-encargo.md)**
(JTBD-1, JTBD-2 · RF-22, RF-23, RF-24, RF-25, RF-26, RF-29, RF-33, RF-34, RF-36, RF-40; 19 criterios)

> **Como** diseñador que ha terminado de preparar un encargo, **quiero** obtener su
> contrato en PDF con los datos, los entregables y la documentación de ese encargo,
> **para** responder al cliente cuanto antes sin montar el documento a mano ni
> comprometerme a algo que no es lo pactado.

**El encargo de referencia** es el 20260031 de «Interiorismos García», proyecto «Reforma para baño estrecho», con comienzo el 05/02/2027, las horas del contrato 20240024 en tres entregables y dos tipos de documentación.

**CA-1 — El contrato lleva los datos del encargo** \
**DADO** el encargo de referencia \
**CUANDO** el diseñador genera el contrato el 01/02/2027 \
**ENTONCES** el PDF muestra el número 20260031, el cliente, el proyecto, la fecha 01/02/2027, un importe total de 448,18 €, un anticipo de 224,09 €, un último pago de 224,09 €, el comienzo el 05/02/2027, un plazo de realización de 5 días laborables y uno de cambios de 10 días laborables \
**Y** no queda ningún dato de la plantilla sin sustituir

**CA-13 — A un encargo incompleto no se le genera el contrato, y se dice todo lo que falta** \
**DADO** que al encargo de referencia le falta lo que dice cada fila \
**CUANDO** el diseñador intenta generar el contrato \
**ENTONCES** no aparece ningún PDF, el encargo sigue «en preparación» y el aviso dice exactamente lo que falta

| Le falta | El aviso nombra |
|---|---|
| El cliente | el cliente |
| El proyecto | el proyecto |
| La fecha de comienzo | la fecha de comienzo |
| Los entregables | los entregables |
| La documentación | la documentación requerida |
| Las horas del segundo de sus tres entregables | ese entregable, con su nota |
| El proyecto y la documentación | los dos, en el mismo aviso |

**CA-17 — Un encargo con «PDF generado» se puede leer, pero no cambiar** \
**DADO** que el encargo 20260031 tiene el PDF generado \
**CUANDO** el diseñador lo abre \
**ENTONCES** ve todos sus datos y la fecha en que se generó el PDF \
**Y** no puede cambiar el cliente, el proyecto, la fecha de comienzo, los entregables, sus notas, la documentación, las órdenes ni las horas, ni volver a generar el contrato

---

## 6. Tickets de Trabajo

Los tres tickets son de E3-H1 · Generar el contrato de un encargo, la Historia 3 de la
[§5](#5-historias-de-usuario): el de base de datos (E3-H1.T3), el de backend (E3-H1.T4) y
el de frontend (E3-H1.T5). La historia tiene siete tickets, que escribió la skill
`draft-tickets` del arnés justo antes de implementarla
([prompts.md §6](prompts.md#6-tickets-de-trabajo)). Están en la sección «Tickets» de
[la historia](docs/backlog/E3-generar-contrato-pdf/E3-H1-generar-el-contrato-de-un-encargo.md#tickets),
con su cobertura, sus dependencias y su orden. Los tres ya están implementados: cada uno
cuenta de dónde partía, qué entrega, cómo se implementó y cómo se comprobó, según el
cambio de OpenSpec archivado
([design.md](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/design.md),
[tasks.md](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/tasks.md)).

Las capas de los tickets son las de la definición de terminado y siguen los componentes
de la [§2.2](#22-descripción-de-componentes-principales): Dominio, Aplicación (encargos
abiertos y arranque), Persistencia, Interfaz, Configuración, Contrato (el PDF y su
plantilla) y Entorno (imagen Docker, scripts e integración continua).

**Cómo es un ticket aquí**

- **No define criterios:** cierra los de su historia. **Tampoco diseña:** las columnas,
  los tipos o los componentes se deciden en el cambio de OpenSpec, con los tests
  primero. En la Entrega 1, cada ticket llevaba aquí un alcance técnico previsto; ahora
  que están implementados, lleva lo que se hizo.
- **Declara una naturaleza y unas capas.** Su definición de terminado se compone con las
  condiciones de [definition-of-done.md](docs/definition-of-done.md): las del proyecto,
  las de su naturaleza, las de sus capas y las suyas propias. Cada condición dice cómo se
  garantiza: `[CI]` (bloquea la fusión), `[revisión]` (la revisión adversarial) o
  `[manual]`.
- **Un cambio de OpenSpec por historia,** con un grupo de tareas por ticket, en una rama
  y un pull request por historia (`e3/e3-h1-generate-contract`, PR #60). Cada ticket sigue
  estos pasos:
  1. `/openspec-apply-change` con las tareas de su grupo, haciendo un commit por tarea
     (`feat(E3-H1.T4): …`) solo si `tests.sh` pasa;
  2. `/openspec-verify-change`;
  3. `/adversarial-review`, cuyos hallazgos decide el usuario;
  4. el push.

  El último ticket archiva el cambio y abre el pull request.

**Definición de terminado común.** Los tres son de naturaleza Funcionalidad, así que
comparten estas condiciones:

- **P-1** `./tests.sh` pasa en la integración continua tras el push del ticket: lint,
  formato, tests de los tres niveles y prueba de humo. `[CI]`
- **P-2** Cada test cita en su nombre o en su docstring el RF, RNF o ADR que prueba. `[CI]`
- **P-3** Se ha hecho `/adversarial-review` sobre los commits del ticket; el veredicto no es
  FAIL y cada Major está corregido o aceptado por el usuario. `[manual]`
- **P-4** Cada tarea del ticket está marcada en el `tasks.md` del cambio y tiene su propio
  commit en Conventional Commits, con el id del ticket como ámbito. `[manual]`
- **P-5** Ningún fichero tiene una firma, un IBAN o un email que no sean de ejemplo; el
  único email real admitido es `3dmagister@gmail.com`. `[CI]` en el código, los tests y la
  configuración de ejemplo; `[revisión]` en el resto.
- **P-6** Los términos del dominio en el código son los de «En código» del glosario, y un
  término nuevo está añadido al glosario. `[revisión]`
- **N-FUN-1** Cada criterio que el ticket cierra tiene un scenario en las specs del cambio
  y un test que comprueba su `THEN`. `[revisión]`
- **N-FUN-2** Los criterios que el ticket cierra se han recorrido de punta a punta en la
  aplicación arrancada con `./start.sh`: al terminar el ticket, si tiene capa de
  interfaz; si no, al terminar la historia. Lo que tiene un test de `tests/browser` no se
  vuelve a recorrer a mano. `[manual]`

**Dependencias y orden:** de E3-H1.T1 a E3-H1.T7, en orden. Los tres de esta sección son
E3-H1.T3, E3-H1.T4 y E3-H1.T5.

```mermaid
flowchart LR
  EXT1(["E2-H4 - Conocer los plazos del encargo (entregada)"]) --> T1
  EXT1 --> T7
  T1["E3-H1.T1 - Lo que el encargo aporta a su contrato"]
  T2["E3-H1.T2 - El contrato en PDF con el texto de la plantilla"]
  T3["E3-H1.T3 - Guardar la fecha y el nombre del último PDF"]
  T4["E3-H1.T4 - Generar el contrato y dejarlo en el directorio de salida"]
  T5["E3-H1.T5 - Generar el contrato desde la página"]
  T6["E3-H1.T6 - Decir por qué no se puede generar"]
  T7["E3-H1.T7 - El encargo con «PDF generado», en solo lectura"]
  T1 --> T2
  T1 --> T3
  T1 --> T4
  T1 --> T6
  T4 --> T5
  T5 --> T6
  T2 -.-> T4
  T3 -.-> T4
  T2 -.-> T5
  T3 -.-> T7
  T4 -.-> T7
  T5 -.-> T7
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

**Ticket 1**

**Base de datos · E3-H1.T3 · Guardar la fecha y el nombre del último PDF**
(Funcionalidad · Persistencia · talla S · riesgo bajo)

- **Punto de partida:** el esquema está en su versión 5. Desde E3-H1.T1, el encargo se
  bloquea en el dominio con la fecha y el nombre de su PDF, pero no se guardan: al
  reiniciar se perderían.
- **Entrega:** la fecha y el nombre del fichero del último PDF se guardan y se recuperan,
  también tras un cierre forzado y en una base de datos anterior.
- **Cómo se implementó:**
  - `persistence/migrations.py`: la migración 6 añade a `jobs` `last_pdf_date`, como
    texto ISO ([ADR-0019](docs/architecture/adr/0019-fechas-como-texto-iso.md)), y
    `last_pdf_file_name`, las dos `NULL` sin PDF y con un `CHECK` que obliga a que vayan
    juntas. Están en la fila del encargo, así que se guardan en la misma transacción que
    su estado.
  - `sqlite_repository.py` y `memory_repository.py` guardan y leen el último PDF en
    `add`, `save`, `get` y `list_jobs`.
  - `domain/job.py`: un encargo «PDF generado» sin PDF no se puede construir.
  - Tests en `test_migrations.py` (desde la versión 5, con los datos y la copia previa),
    `test_job_repository.py` (en memoria y en SQLite, también con un repositorio nuevo
    sobre la misma base de datos), `test_durability.py` (cierre forzado) y `test_job.py`.
  - Commits: `7e3863c`, y los arreglos de la revisión `7991e8c` y `ae49bd2`.
- **Cierra:** ningún criterio, porque todos se comprueban desde la pantalla.
- **Contribuye a:** CA-16 «El encargo queda con «PDF generado» y la fecha del PDF».
- **Depende de:** E3-H1.T1.
- **Nota de riesgo:** si la fecha no se guarda, la lista la muestra igual hasta que se
  reinicia la herramienta: comprobarla con un repositorio nuevo sobre la misma base de
  datos.
- **Definición de terminado, además de la común:**
  - **C-DAT-1** Un cambio de esquema es una migración nueva y numerada, nunca la edición
    de una existente, con un test que migra desde la versión anterior y comprueba la copia
    previa. `[revisión]`
  - **C-DAT-2** Cada método nuevo o modificado del repositorio pasa los mismos tests con
    el repositorio en memoria y con SQLite. `[revisión]`
- **Cómo se comprobó:** el 22/12/2026, con 965 tests. Revisión adversarial PASS, con
  sus dos Minor corregidos
  ([informe](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/reports/2026-12-22-adversarial-review-E3-H1.T3.md)).

**Ticket 2**

**Backend · E3-H1.T4 · Generar el contrato y dejarlo en el directorio de salida**
(Funcionalidad · Aplicación, Entorno · talla L · riesgo alto)

- **Punto de partida:** el encargo da los datos de su contrato (E3-H1.T1) y
  `contract_pdf/` los compone en PDF (E3-H1.T2), pero nada los une, y la herramienta aún no
  escribe ningún fichero fuera de la base de datos. `start.sh` monta `/output`, pero la
  herramienta no recibe esa ruta.
- **Entrega:** generar comprueba el encargo, deja el PDF en el directorio de salida y
  bloquea el encargo, en el orden de
  [ADR-0023](docs/architecture/adr/0023-pdf-con-jinja2-y-weasyprint.md); si falla
  cualquier paso, el encargo no se bloquea.
- **Cómo se implementó:**
  - `contract_folder.py`: `ContractFolder` escribe el PDF en `.contrato-<número>.tmp`, lo
    lleva a disco (`fsync`), sustituye el definitivo con `os.replace`, borra el anterior
    si tenía otro nombre y lleva a disco también el directorio. Cualquier `OSError` es
    `ContractNotSavedError`, un error del dominio.
  - `open_jobs.py`: `generate_contract(job)` pide el contrato al encargo con la fecha de
    España, compone el PDF en memoria, lo deja en la carpeta y, por último, marca el
    encargo y lo guarda. Si el guardado falla, deshace la marca, porque todas las
    pestañas comparten esa instancia. `contract_obstacles(job)` dice lo que falta. El
    constructor recibe dos roles nuevos: la función que compone el PDF y dónde dejarlo
    (`ContractStore`, [§4.4](#44-del-servicio-al-directorio-de-salida-contractstore)).
  - Todo ocurre sin ceder el hilo: un contrato tarda 0,37 s, y así ninguna otra pestaña
    cambia el encargo mientras se genera.
  - `start.sh` pasa `CONTRACTMAKER_OUTPUT_DIR`, y `main.py` crea la carpeta y el que
    compone el PDF; sin la variable, usa un directorio temporal y lo avisa.
  - Tests en `test_contract_folder.py` (el fichero queda entero, con los permisos
    normales y sin temporales, y un fallo en cada paso), `test_open_jobs.py` (la fecha de
    España con el reloj a las 23:30 UTC, un fallo en cada paso deja el encargo en
    preparación, y dos pestañas), `test_durability.py` (`SIGKILL` después de generar),
    `test_start_script.py` y `test_startup.py`.
  - Commits: `fd1126c`, `618aac0` y `c97ee6b`, y los arreglos de la revisión `4c185a2`
    (no borrar el PDF anterior cuando es el mismo fichero, en un disco que no distingue
    mayúsculas), `efb182a` (llevar el directorio a disco antes de guardar el encargo) y
    `d923074`.
- **Cierra:** ningún criterio, porque aún no se genera desde la pantalla.
- **Contribuye a:** CA-1 a CA-14, CA-16, CA-18 y CA-19.
- **Depende de:** E3-H1.T1; E3-H1.T2 y E3-H1.T3, solo para cerrar.
- **Nota de riesgo:** las pestañas comparten el mismo encargo en memoria: si se bloquea y
  después falla el guardado, quedaría bloqueado en pantalla y sin bloquear en disco.
  Probar un fallo en cada paso.
- **Definición de terminado, además de la común:**
  - **C-APP-1** La interfaz solo cambia encargos a través de `OpenJobs`: no importa la
    persistencia, el contrato del repositorio ni `sqlite3`. `[CI]`
  - **C-APP-2** Cada operación nueva de `OpenJobs` que cambia un encargo tiene un test con
    dos pestañas sobre el mismo encargo. `[revisión]`
  - **C-ENT-1** La CI solo ejecuta `./tests.sh` y `./tests-browser.sh`; una comprobación
    nueva se añade a uno de los dos. `[revisión]`
  - **C-ENT-2** Cada dependencia va con versión exacta (`==`) en `requirements*.txt`.
    `[CI]`
  - **C-ENT-3** Si cambia cómo se arranca o se prueba, se actualizan la §1.4 del
    `README.md` y «Comandos» de `CLAUDE.md`. `[revisión]`
- **Cómo se comprobó:** el 23/12/2026, con 995 tests. Revisión adversarial PASS WITH
  GAPS: los dos Major y un Minor, corregidos; el otro Minor pasó a E3-H1.T5
  ([informe](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/reports/2026-12-23-adversarial-review-E3-H1.T4.md)).

**Ticket 3**

**Frontend · E3-H1.T5 · Generar el contrato desde la página**
(Funcionalidad · Interfaz · talla L · riesgo alto)

- **Punto de partida:** `OpenJobs` ya genera el contrato (E3-H1.T4), pero la página del
  encargo no tiene botón. Cada campo pasa su valor al encargo al salir de él, y en un
  navegador el clic en un botón puede llegar antes que esa salida, como ya pasaba con
  «Quitar».
- **Entrega:** la página del encargo tiene el botón «Generar contrato», confirma el PDF
  generado y avisa si no se ha podido guardar.
- **Cómo se implementó:**
  - `ui/page_fields.py`: `PageFields`, el registro de los campos de la página, que lleva
    `JobSaver`. Cada campo dice si tiene algo escrito que el encargo no ha tomado, cómo
    tomarlo y qué decir si no es válido. Al pulsar «Generar contrato» se toma lo
    pendiente, y si algo sigue pendiente es que no es válido y no se genera: así da igual
    en qué orden lleguen el clic y la salida del campo.
  - `ui/contract_generation.py`: `ContractGeneration`, al final de la página, con
    «Generar contrato», el único botón principal; la notificación «PDF generado: 20260031 -
    Interiorismos García.pdf»; y, encima del botón, los avisos de que no se ha podido
    guardar.
  - Si otra ventana ha cambiado el encargo (`OpenJobs.changes_of`), la página se vuelve a
    pintar y avisa, sin generar. Con un dato no válido no se vuelve a pintar, para no
    perder lo escrito.
  - Los estados nuevos, en el catálogo, y el componente y el patrón de tomar lo
    pendiente, en la [guía de interfaz](docs/interfaz.md), con la aprobación del usuario.
  - Tests en `tests/ui/test_page_fields.py` y `test_contract_generation.py` (CA-1 a CA-12
    y CA-19 desde la página, y el fallo de cada directorio), y en `tests/browser`:
    escribir horas y pulsar «Generar contrato» sin salir del campo, con el ratón y con el
    teclado, y sin desplazamiento horizontal.
  - Commits: `2211650`, `65d9e81`, `da53cf6` y `9e1a3f6`, y los arreglos de la revisión:
    `1043d05` (no generar desde una página atrasada), `fa926a4` (no perder al repintar el
    aviso de un cambio sin guardar), `16d2c25` (no repintar con un dato no válido),
    `a2a88dd` (el botón solo responde al primer clic) y `32814d3` (dos tests que no
    notaban el fallo).
- **Cierra:** CA-1 a CA-12 y CA-19.
- **Depende de:** E3-H1.T4; E3-H1.T2, solo para cerrar.
- **Nota de riesgo:** si el clic llega antes que la salida del campo que se estaba
  escribiendo, el contrato saldría con las horas anteriores, sin ningún aviso. Probarlo
  en `tests/browser`.
- **Definición de terminado, además de la común:**
  - **C-UI-1** Los textos que ve el usuario están en castellano, y los importes y las
    fechas, como «1.234,56 €» y «dd/mm/aaaa». `[revisión]`
  - **C-UI-2** Cada pantalla o componente nuevo tiene un test en `tests/ui` con la
    fixture `user` de NiceGUI. `[revisión]`
  - **C-UI-3** Las pantallas que toca el ticket se usan a 1366 × 768 sin desplazamiento
    horizontal. `[manual]`
  - **C-UI-4** Los colores salen del tema: ningún color literal fuera de
    `ui/theme.py`. `[CI]`
  - **C-UI-5** Cada componente nuevo o modificado lista sus estados en su docstring, los
    tiene en el catálogo de estados y sigue la guía de interfaz. `[revisión]`
  - **C-UI-6** La lista de revisión manual de la guía de interfaz se ha pasado sobre los
    estados del catálogo que toca el ticket. `[manual]`
  - Un PDF generado de madrugada lleva la fecha de España y es del usuario del equipo.
    *(propia)*
- **Cómo se comprobó:** el 23/12/2026, con 1036 tests y 20 con navegador. Se recorrieron
  CA-1 a CA-12 y CA-19 contra `./start.sh` a 1366 × 768, con Chromium automatizado y
  abriendo los PDF, y uno generado a las 02:27 de España lleva esa fecha y es del usuario
  del equipo. Revisión adversarial
  PASS WITH GAPS, en dos pasadas, con todos los hallazgos resueltos
  ([informe](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/reports/2026-12-23-adversarial-review-E3-H1.T5.md)).

---

## 7. Pull Requests

Cada historia es una rama corta que vuelve a `main` por un pull request. El PR se abre al
terminar el último ticket, con el cambio de OpenSpec ya archivado y la integración continua
en verde: los trabajos `checks` y `browser`, que exige la regla de la rama. Se fusiona sin
aplastar los commits, porque cada ticket es un grupo de commits con su ámbito
(`feat(E3-H1.T4): …`), y eso es lo que mira su revisión adversarial. El PR solo cuenta qué
entrega y qué criterios cierra; remite a las notas de `tasks.md` y a los informes de
revisión. Hasta el punto de esta entrega se han fusionado 66 PR. Los tickets de I0 y de
E1-1 iban cada uno en su PR, y desde E1-H2 va un PR por historia.

**Pull Request 1**

**[#8 · I0-T2 · Configuración, persistencia, cálculo y una pantalla mínima](https://github.com/albertojimenezramiro/contractmaker/pull/8)**
(41 commits)

Segundo ticket del esqueleto: el módulo de cálculo con `Decimal`, la configuración en
TOML, el repositorio en SQLite con migraciones y una página que crea encargos y los
lista. Pasó la revisión adversarial con veredicto PASS WITH GAPS. Sus 8 hallazgos se
trataron uno a uno antes de archivar: 6 corregidos, 1 aplazado a E3 y parte de otro a
E1. Uno de ellos (AR-2, perder el último cambio en un apagón) cambió la decisión de
persistencia: ADR-0016 reemplaza a ADR-0014.

**Pull Request 2**

**[#49 · E2-H1 · Estimar las órdenes habituales de un entregable](https://github.com/albertojimenezramiro/contractmaker/pull/49)**
(62 commits)

La primera historia de E2, en cinco tickets: del cálculo de las órdenes de trabajo en el
dominio a la rejilla de horas de la página del encargo, con la confirmación al quitar un
entregable que tiene horas. Cierra CA-1 a CA-14. La base de datos pasa a la versión 5,
con una copia previa al arrancar, y SQLite comprueba las claves foráneas (ADR-0022). Las
cinco revisiones adversariales encontraron 20 hallazgos. La de E2-H1.T3 dio FAIL por un
Blocker: al añadir un entregable, el primero no se reordenaba en pantalla. No se pasó al
ticket siguiente hasta corregirlo, y una segunda revisión dio PASS
([informe](openspec/changes/archive/2026-12-21-e2-h1-estimate-default-work-orders/reports/2026-12-21-adversarial-review-E2-H1.T3.md)).

**Pull Request 3**

**[#60 · E3-H1 · Generar el contrato de un encargo](https://github.com/albertojimenezramiro/contractmaker/pull/60)**
(70 commits)

Es la funcionalidad que funciona de punta a punta en esta entrega, y la historia de la
[§6](#6-tickets-de-trabajo). Tiene siete tickets: desde que el encargo dice lo que le falta
para generar el contrato hasta el PDF en el directorio de salida, con el encargo en solo
lectura, también en otra ventana. Cierra CA-1 a CA-19 y estrena la spec `contracts` y la
plantilla del contrato con Jinja2 y WeasyPrint (ADR-0023). Las siete revisiones
adversariales encontraron 30 hallazgos, y el usuario decidió todos antes de archivar. Dos
eran de E3-H1.T4 y podían dejar un encargo en «PDF generado» sin su PDF:

- si el cliente solo cambiaba en mayúsculas y el disco no las distingue, se borraba el PDF
  recién generado;
- tras un corte de luz, el directorio de salida no se había llevado a disco.

Los dos se corrigieron en el mismo ticket
([informe](openspec/changes/archive/2026-12-23-e3-h1-generate-contract/reports/2026-12-23-adversarial-review-E3-H1.T4.md)).
