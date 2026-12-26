# ContractMaker

Herramienta local para que un estudio de renders arquitectónicos (3DMagister, marca
ficticia) prepare ofertas: estima los entregables por órdenes de trabajo, calcula
importes, IVA, pagos y plazos, y genera el contrato en PDF firmado. Proyecto final del
máster IA4Devs.

> **Estado:** iteración 0 terminada (esqueleto andante: la herramienta arranca, crea
> encargos y los muestra en la lista). E1 tiene sus historias y criterios de aceptación
> escritos, y los tickets de E1-1, y es la siguiente en implementarse. Orden de entrega en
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
| [E1](docs/backlog/E1-crear-encargo/README.md) · Crear un encargo y elegir lo que incluye | Dar de alta el encargo (cliente, proyecto, fecha de comienzo) con su número de contrato; elegir los entregables con una nota y la documentación que debe aportar el cliente | Historias y criterios escritos, y los tickets de E1-1 |
| [E2](docs/backlog/E2-estimar-precio-y-plazo/README.md) · Estimar el precio y el plazo | Estimar cada entregable por órdenes de trabajo; ver importes, subtotal, IVA, total, pagos y plazos calculados, y el desglose | Pendiente |
| [E3](docs/backlog/E3-generar-contrato-pdf/README.md) · Generar el contrato en PDF | Generar el contrato completo y firmado, con su presupuesto simplificado | Pendiente |
| [E5](docs/backlog/E5-corregir-oferta/README.md) · Corregir una oferta ya generada | El encargo queda bloqueado al generar el PDF; volver a ponerlo en preparación, corregirlo y regenerar | Pendiente |
| [E4](docs/backlog/E4-ofertas-urgentes/README.md) · Ofertas urgentes | Recargo del 50 %, cláusula de urgencias y plazo acordado | Pendiente |
| [E6](docs/backlog/E6-ajustar-lo-negociado/README.md) · Ajustar lo negociado (Should) | Cambiar la tarifa de una orden en un encargo y el plazo de cambios | Pendiente |

**Alcance para el máster.** Cada funcionalidad imprescindible es una épica, redactada aquí
como historia de usuario. Sus historias del backlog la dividen en partes que se entregan
por separado; la [§5](#5-historias-de-usuario) muestra las de E1.

- **Imprescindibles, el flujo principal de punta a punta:**
  - **E1:** como diseñador, quiero dar de alta el encargo y elegir qué incluye, para no
    copiar párrafos de contratos anteriores.
  - **E2:** como diseñador, quiero estimar cada entregable por órdenes de trabajo y que
    los importes, pagos y plazos se calculen solos, para no copiar bloques de filas ni
    recalcular a mano.
  - **E3:** como diseñador, quiero generar el contrato completo y firmado en PDF, para
    enviarlo sin retocarlo fuera de la herramienta.
- **Deseables, si da tiempo: E5 y E4.** En el producto son imprescindibles (Must en el
  PRD), pero el flujo principal funciona sin ellas.
- **Fuera de la entrega final: E6** (Should en el PRD).

Es viable porque I0 ya dejó funcionando el stack completo (interfaz, dominio y SQLite, con
integración continua), y las historias se dividen en tickets de una sesión de trabajo.

Los principios que guían el producto son: «lo que se puede calcular, se calcula», «se
elige, no se redacta» y «el envío es cosa del diseñador».

### **1.3. Diseño y experiencia de usuario:**

Hoy solo existe el esqueleto de I0: la página de inicio crea un encargo con el cliente y
lo muestra en la lista, con su número y su estado. Las pantallas del recorrido llegarán
con E1, después de la guía de interfaz.

![Página de inicio del esqueleto de I0, con tres encargos de ejemplo](docs/capturas/inicio.png)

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
ordenador y para usarse sin instrucciones (RNF-2, RNF-9, RNF-10).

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
contenedor y **se pierden al pararlo**; la página de inicio lo avisa. `start.sh` siempre
pasa el directorio de datos.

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
| Persistencia | SQLite con el módulo `sqlite3`, detrás de un repositorio | [ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md) |
| Importes | `Decimal`, guardado como texto; redondeo solo en el módulo de cálculo | [ADR-0012](docs/architecture/adr/0012-decimal-y-texto-en-sqlite.md) |
| Configuración y catálogos | Ficheros TOML | [ADR-0009](docs/architecture/adr/0009-configuracion-en-toml.md) |
| Empaquetado | Imagen Docker, arrancada con `start.sh` | [ADR-0001](docs/architecture/adr/0001-docker-local.md), [ADR-0015](docs/architecture/adr/0015-script-de-arranque-aviso-directorio-de-red.md) |
| Tests y calidad | pytest en tres niveles, Ruff | [ADR-0010](docs/architecture/adr/0010-tests-en-tres-niveles-sin-navegador.md), [ADR-0011](docs/architecture/adr/0011-integracion-continua-github-actions.md) |
| Integración continua | GitHub Actions | [ADR-0011](docs/architecture/adr/0011-integracion-continua-github-actions.md) |
| PDF del contrato | Pendiente de decidir antes de E3 (D-11); la prueba de concepto de D-4 usó Jinja2 y WeasyPrint | — |

### **2.2. Descripción de componentes principales:**

| Componente | Dónde | Qué hace |
|---|---|---|
| Interfaz | `contractmaker/ui/` | Páginas y componentes de NiceGUI, cada uno una clase reutilizable (el formulario de nuevo encargo, la lista de encargos). Se ejecuta en el servidor; el navegador solo muestra |
| Encargos abiertos | `contractmaker/open_jobs.py` | Entre la interfaz y el repositorio: una única instancia de cada encargo, para que dos pestañas no se pisen (§4.2) |
| Dominio | `contractmaker/domain/` | El encargo y sus reglas, los cálculos con `Decimal` (importes, número de contrato, fechas en hora de España), el catálogo y el diseñador. Define el repositorio como interfaz (§4.3). No importa nada de la interfaz ni de la persistencia |
| Persistencia | `contractmaker/persistence/` | El repositorio en SQLite, con el esquema versionado por migraciones y una copia de seguridad antes de cada migración; cada cambio se confirma en disco para que sobreviva a un apagón. Una versión en memoria para los tests |
| Configuración | `contractmaker/configuration/` | Lee los datos del diseñador y los catálogos de ficheros TOML; si falta alguno, usa el de ejemplo y avisa |
| Arranque | `main.py`, `start.sh`, `Dockerfile` | `start.sh` construye la imagen y la arranca con los directorios del equipo montados; `main.py` comprueba la configuración y la base de datos antes de abrir el puerto |

### **2.3. Descripción de alto nivel del proyecto y estructura de ficheros**

La estructura sigue las capas de ADR-0003, y los tests siguen los niveles de ADR-0010:

```text
contractmaker/          Código de la aplicación
├── ui/                 Interfaz (NiceGUI)
├── domain/             Dominio: no depende de las otras capas
├── persistence/        SQLite, migraciones y repositorio en memoria
├── configuration/      Lectura de los ficheros TOML
└── open_jobs.py        Encargos abiertos, entre la interfaz y el repositorio
tests/
├── domain/             Reglas y cálculos, sin interfaz ni base de datos
├── integration/        Repositorio, migraciones, arranque, filtro de Host
├── ui/                 Interfaz con el simulador de NiceGUI, sin navegador
└── browser/            Unos pocos tests con un navegador real (Playwright), aparte de tests.sh
config-sample/          Datos del diseñador, firma y catálogos de ejemplo
docs/
├── prd/                PRD, hallazgos y mediciones de la línea base
├── architecture/       Mapa de decisiones, ADR, C4 y hallazgos
├── backlog/            Épicas, historias, criterios y tickets
├── capturas/           Capturas de pantalla de la herramienta
├── definition-of-done.md  Definición de terminado de los tickets
├── glossary.md         Glosario: qué significa cada término y cómo se llama en código
└── prompts.md          Registro completo de los prompts de todas las sesiones
openspec/               Cambios de OpenSpec (uno por ticket en I0 y uno por historia desde E1) y sus specs
harness/                Copia de consulta de los plugins del arnés de IA
.claude/
├── agents/             Subagente code-reviewer (revisión adversarial del código)
└── skills/             Skill adversarial-review y enlaces a las skills de OpenSpec
.agents/skills/         Skills de OpenSpec, instaladas en el proyecto
.github/workflows/      Integración continua: ci.yml ejecuta tests.sh y tests-browser.sh
main.py, start.sh, tests.sh, tests-browser.sh, Dockerfile, pyproject.toml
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
    rama["Rama corta<br/><i>un ticket = un grupo de tareas del cambio de su historia</i>"]
    local["./tests.sh<br/><i>en Docker</i>"]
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
- **Sin datos personales en el repositorio:** la firma, el IBAN y el email reales del
  diseñador nunca entran en el repositorio; solo los de ejemplo, en `config-sample/`.
  Con una configuración propia sin firma, la herramienta no usa nunca la de ejemplo.

### **2.6. Tests**

179 tests, con un 100 % de cobertura de líneas, que se ejecutan en unos 9 segundos
dentro de Docker ([ADR-0010](docs/architecture/adr/0010-tests-en-tres-niveles-sin-navegador.md)).
Cada test cita en su nombre o en su docstring el RF o el RNF que prueba, o el ADR si es
técnico. Algunos ejemplos:

- **Dominio:** el importe de una orden redondea el medio céntimo hacia arriba y no al
  par; construir una cantidad desde un `float` es un error; el número de contrato
  sigue la serie sin reiniciarse al cambiar de año (RF-2).
- **Integración:** un encargo guardado sobrevive a matar el proceso con `SIGKILL`
  (RNF-7); una migración que falla deja la base de datos como estaba; un `Host` ajeno
  recibe `400`.
- **Interfaz:** un encargo creado abre su página y está en la lista al volver; dos usuarios
  a la vez reciben números consecutivos distintos.
- **Arquitectura y reglas del proyecto:** el dominio no importa nada de la interfaz, la
  persistencia, NiceGUI ni `sqlite3` (ADR-0003); la interfaz no importa la persistencia;
  cada test cita lo que prueba; solo entran datos de ejemplo del diseñador; cada
  dependencia va con versión exacta.

Antes del pull request de cada ticket pasa una **revisión adversarial** por un agente
sin el contexto de la conversación, que hace *mutation testing*: introduce fallos a
propósito y comprueba si los tests los detectan. En I0-T2 sobrevivieron 5 de los 9
mutantes (dos de ellos porque `start.sh` no tenía tests), y de ahí salieron tests
nuevos, como aplicar varias migraciones seguidas o comprobar lo que `start.sh` le pasa a
Docker
([informe](openspec/changes/archive/2026-12-11-i0-t2-config-persistence/reports/2026-12-10-adversarial-review.md)).

**Para la entrega final.** El test de punta a punta del flujo principal será un test de
interfaz con la fixture `user` de NiceGUI y la base de datos SQLite real: crea un encargo,
elige un entregable, lo estima, genera el PDF y comprueba el fichero generado. Recorre
todas las capas salvo el propio navegador, que ADR-0010 dejó fuera, y la prueba de humo
de `tests.sh` arranca además la imagen de producción. Para probarla en local, llegarán un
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
        integer agreed_turnaround_days "opcional; se pone y cuenta solo si es urgente (E4)"
        integer agreed_revision_days "opcional; se pone y cuenta solo si no es urgente (E6)"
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

Modelo lógico del MVP. Los nombres son los del glosario («En código»). Hoy están implementados `Job`, con el número, el cliente, el proyecto,
el estado (versión 1 del esquema) y la fecha de comienzo (versión 2), `Deliverable`
(versión 3), `RequiredDocument` (versión 4) y, en la versión 5, `WorkOrder` (la tabla
`job_work_orders`, que guarda la orden tal como quedó fijada en el encargo, con su
descripción, su tarifa y su lugar en el catálogo) y `EstimateLine` (la tabla
`estimate_lines`); en la versión 6, `Job` guarda la fecha y el nombre del fichero de su
último PDF; en la versión 7, `Job` guarda si es urgente; y, en las versiones 8 y 9, su plazo
de realización acordado y su plazo de cambios acordado. Al guardar un encargo se
borran sus líneas, sus entregables, sus órdenes fijadas y su documentación requerida y se
insertan los actuales en orden: por eso el `id` de `Deliverable` da también el orden en que
se añadieron (RF-9), y el de `RequiredDocument`,
el orden entre dos documentos con la misma posición en el catálogo (RF-12). Los dos cambian
en cada guardado, y nada fuera de la persistencia los usa; las líneas de un entregable se
escriben con el `id` que acaba de recibir. Las claves foráneas entre tablas se comprueban,
y los hijos se borran antes que sus padres
([ADR-0022](docs/architecture/adr/0022-claves-foraneas-comprobadas.md)). El resto lo añade
cada cambio de OpenSpec con su migración, que también decide los nombres de tabla, los
tipos de SQLite (las horas y las tarifas, como texto) y cómo se aplica cada restricción
([ADR-0014](docs/architecture/adr/0014-sqlite-repositorio-totales-en-el-dominio.md),
[ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).
Ningún importe, total ni plazo calculado se guarda: los calcula el dominio. El catálogo
y los datos del diseñador no están en la base de datos: se leen de ficheros TOML
([ADR-0009](docs/architecture/adr/0009-configuracion-en-toml.md)). Por eso el modelo no
tiene claves foráneas hacia el catálogo, sino copias de sus textos (RF-39). En el código,
`RequiredDocument` es la documentación que pide un encargo, y el tipo del catálogo del que
se copia es `RequiredDocumentType`, como `Deliverable` y `DeliverableType`.

### **3.2. Descripción de entidades principales:**

| Entidad | Qué es | Claves y restricciones | Requisitos |
|---|---|---|---|
| `Job` (encargo) | Lo que se registra para preparar una oferta | PK `contract_number`, que no se edita y continúa la serie sin reiniciarse al cambiar de año. Cliente, proyecto y fecha de comienzo pueden quedar vacíos | RF-1, RF-2, RF-43, RF-40, RF-13, RF-20, RF-38, RF-29 |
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
| `agreed_turnaround_days` | entero | sí | se pone y cuenta solo si es urgente; se conserva al cambiar la urgencia | Plazo de realización acordado (RF-38, E4) |
| `agreed_revision_days` | entero | sí | se pone y cuenta solo si no es urgente; se conserva al cambiar la urgencia | Plazo de cambios acordado (RF-20, E6) |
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
dos interfaces internas por las que pasa todo. Este es su estado tras I0; crecen con
cada épica.

### 4.1. Superficie HTTP

| Ruta | Qué devuelve |
|---|---|
| `GET /` | La página de inicio: el formulario para crear un encargo y la lista de encargos |
| `GET /encargo/{número}` | La página de un encargo: sus datos y sus entregables, que se guardan al cambiarlos. Si no hay ningún encargo con ese número, lo dice, con el enlace a la lista |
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

El ticket E1-1.1 amplía `create` para que reciba también el proyecto y la fecha de
comienzo ([§6](#6-tickets-de-trabajo)).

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
| `last_contract_number() -> ContractNumber \| None` | El último número de la serie de RF-2, o `None` si no hay encargos |

---

## 5. Historias de Usuario

E1 tiene cinco historias, cada una con sus criterios de aceptación en
DADO/CUANDO/ENTONCES ([E1](docs/backlog/E1-crear-encargo/README.md)). Las escribieron
las skills `draft-stories` y `write-acceptance-criteria` del arnés, con una plantilla
común y revisadas una a una ([prompts.md §5](prompts.md#5-historias-de-usuario)). Estas
son las tres primeras, con algunos de sus criterios. En los ejemplos, el número de
contrato es el año de creación seguido de un correlativo que continúa la serie anterior,
que termina en el 20240024 (RF-2): por eso el primer encargo de 2026 recibe el 20260025.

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

**[E1-H2 · Ver la lista de encargos](docs/backlog/E1-crear-encargo/E1-H2-ver-la-lista-de-encargos.md)**
(JTBD-4 · RF-5, RF-6 · RNF-6; 8 criterios)

> **Como** diseñador que vuelve a la herramienta para seguir con una oferta, **quiero**
> ver todos mis encargos con sus datos principales sin tener que abrirlos, **para**
> encontrar enseguida el que tengo que preparar.

**CA-1 — Cada encargo muestra sus seis datos sin abrirlo** \
**DADO** que existe el encargo 20260031 de «Interiorismos García», con el proyecto «Reforma para baño estrecho», sin horas y sin PDF generado \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** la fila del encargo muestra: 20260031, «Interiorismos García», «Reforma para baño estrecho», 0,00 €, «sin generar» y «en preparación»

**CA-3 — Sin encargos, la lista lo indica y ofrece crear uno** \
**DADO** que no hay ningún encargo \
**CUANDO** el diseñador ve la lista de encargos \
**ENTONCES** ve un aviso de que no hay encargos \
**Y** tiene una forma directa de crear uno desde ahí

**CA-5 — La lista tiene los 500 encargos en 2 segundos o menos** \
**DADO** que existen 500 encargos \
**CUANDO** el diseñador abre la lista de encargos \
**ENTONCES** en 2 segundos o menos están en la lista los 500 encargos, cada uno con sus seis datos, aunque haya que desplazarse para verlos todos

**Historia de Usuario 3**

**[E1-H3 · Completar los datos del encargo](docs/backlog/E1-crear-encargo/E1-H3-completar-los-datos-del-encargo.md)**
(JTBD-1 · RF-7 en parte, RF-1, RF-43; 11 criterios)

> **Como** diseñador que vuelve a un encargo a medio preparar, **quiero** abrirlo y
> completar o corregir su cliente, su proyecto y su fecha de comienzo, **para** tener
> la oferta lista sin tener que crear el encargo de nuevo.

**CA-6 — Una fecha no válida no se acepta y se conserva la anterior** \
**DADO** que el encargo 20260031 tiene la fecha de comienzo 05/02/2027 \
**CUANDO** el diseñador intenta cambiarla a «31/02/2027» \
**ENTONCES** ve un aviso en castellano de que la fecha no es válida \
**Y** al volver a abrir el encargo, su fecha de comienzo sigue siendo 05/02/2027

**CA-8 — El número de contrato no se puede cambiar** \
**DADO** que el diseñador tiene abierto el encargo 20260031 \
**CUANDO** quiere cambiar su número de contrato \
**ENTONCES** ve el número 20260031, pero no puede cambiarlo

**CA-11 — Dos pestañas con el mismo encargo no se pisan** \
**DADO** que el encargo 20260031 está abierto en dos pestañas \
**CUANDO** el diseñador cambia el cliente en una pestaña y el proyecto en la otra \
**ENTONCES** al volver a abrir el encargo se ven los dos cambios

---

## 6. Tickets de Trabajo

Los tres tickets son los de E1-1 · Crear un encargo, la siguiente historia que se
implementa. Los escribió la skill `draft-tickets` del arnés justo antes de implementarla
([prompts.md §6](prompts.md#6-tickets-de-trabajo)), y están en la sección «Tickets» de
[la historia](docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md#tickets), con su
cobertura, sus dependencias y su orden. Uno es de backend (dominio y aplicación), otro de
base de datos y otro de frontend.

Las capas de los tickets son las de la definición de terminado y siguen los componentes
de la [§2.2](#22-descripción-de-componentes-principales): Dominio, Aplicación (encargos
abiertos y arranque), Persistencia, Interfaz, Configuración y Entorno (imagen Docker,
scripts e integración continua).

**Cómo es un ticket aquí**

- **No define criterios:** cierra los de su historia. **Tampoco diseña:** las columnas,
  los tipos o los componentes se deciden en el cambio de OpenSpec, con los tests
  primero. Para esta entrega, cada ticket lleva además un **alcance técnico previsto**: lo
  que hoy se espera tocar, como orientación; lo fija el cambio de OpenSpec.
- **Declara una naturaleza y unas capas.** Su definición de terminado se compone con las
  condiciones de [definition-of-done.md](docs/definition-of-done.md): las del proyecto,
  las de su naturaleza, las de sus capas y las suyas propias. Cada condición dice cómo se
  garantiza: `[CI]` (bloquea la fusión), `[revisión]` (la revisión adversarial) o
  `[manual]`.
- **Un cambio de OpenSpec por historia,** con un grupo de tareas por ticket. Cada ticket
  va en su rama (`e1/e1-1.1-…`) y sigue estos pasos:
  1. `/openspec-apply-change` con las tareas de su grupo, haciendo un commit por tarea
     (`feat(E1-1.1): …`) solo si `tests.sh` pasa;
  2. `/openspec-verify-change`;
  3. `/adversarial-review`;
  4. el pull request.

  El último ticket archiva el cambio.

**Definición de terminado común.** Los tres son de naturaleza Funcionalidad, así que
comparten estas condiciones:

- **P-1** `./tests.sh` pasa en el PR del ticket: lint, formato, tests de los tres niveles
  y prueba de humo. `[CI]`
- **P-2** Cada test cita en su nombre o en su docstring el RF, RNF o ADR que prueba. `[CI]`
- **P-3** Se ha hecho `/adversarial-review` sobre la rama del ticket; el veredicto no es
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
  aplicación arrancada con `./start.sh`. `[manual]`

**Dependencias y orden:** E1-1.1, después E1-1.2 y E1-1.3, que pueden ir en paralelo.

```mermaid
flowchart LR
  T1["E1-1.1 - El encargo nace con cliente, proyecto y fecha de comienzo"] --> T2["E1-1.2 - Guardar la fecha de comienzo"]
  T1 --> T3["E1-1.3 - Crear el encargo con los tres datos desde la pantalla"]
  T2 -.-> T3
  EXT1(["Guía de interfaz"]) --> T3
```

Línea continua: impide empezar. Discontinua: solo impide cerrar.

**Ticket 1**

**Backend · E1-1.1 · El encargo nace con cliente, proyecto y fecha de comienzo**
(Funcionalidad · Dominio, Aplicación · talla M · riesgo medio)

- **Punto de partida:** el encargo tiene número, cliente, proyecto y estado, y `OpenJobs`
  lo crea solo con el cliente. El número de contrato ya funciona desde I0, con sus tests:
  es correlativo, no se reinicia con el año, usa el año de España y no se repite entre
  pestañas.
- **Entrega:** el encargo tiene fecha de comienzo, un dato de solo espacios cuenta como
  vacío, una fecha que no existe se rechaza, y se crea con los tres datos a la vez; los
  criterios de numeración, que ya se cumplen, quedan enlazados a sus scenarios y tests.
- **Alcance técnico previsto** (orientativo; lo fija el cambio de OpenSpec):
  - `domain/job.py`: `Job` gana la fecha de comienzo (`start_date`), que puede quedar
    vacía, y un método para cambiarla, como el cliente y el proyecto.
  - El dominio interpreta «dd/mm/aaaa». Rechaza las fechas que no existen, como el 29/02
    de un año no bisiesto, y acepta las anteriores a hoy.
  - Un texto de solo espacios cuenta como vacío.
  - `open_jobs.py`: `OpenJobs.create` recibe el cliente, el proyecto y la fecha.
  - Tests en `tests/domain/test_job.py` y `tests/integration/test_open_jobs.py`.
- **Cierra:** CA-6 «El correlativo sigue la serie dentro del año», CA-7 «El correlativo
  no se reinicia al cambiar de año», CA-8 «El año es el de España» y CA-11 «Dos encargos
  nunca comparten número».
- **Contribuye a:** CA-1 a CA-5, CA-9, CA-12 y CA-13.
- **Depende de:** nada.
- **Nota de riesgo:** que «05/02/2027» se lea como 2 de mayo. Sería un error silencioso:
  la fecha es válida, nadie lo nota, y más adelante movería los plazos del contrato
  (RF-18, RF-19). Probar días menores y mayores que 12 (05/02 y 13/02) y el 29/02 de un
  año no bisiesto.
- **Definición de terminado, además de la común:**
  - **C-DOM-1** Ningún módulo del dominio importa la interfaz, la persistencia, la
    configuración, `open_jobs`, NiceGUI, `sqlite3` ni `tomllib`. `[CI]`
  - **C-DOM-2** Horas, tarifas e importes son `Decimal`, y solo se redondea en
    `domain/calculation.py`, con `ROUND_HALF_UP`. `[revisión]`
  - **C-DOM-3** Las fechas y los años salen del reloj inyectado, en hora de España; nunca
    de `datetime.now()` sin zona. `[revisión]`
  - **C-APP-1** La interfaz solo cambia encargos a través de `OpenJobs`: no importa la
    persistencia, el contrato del repositorio ni `sqlite3`. `[CI]`
  - **C-APP-2** Cada operación nueva de `OpenJobs` que cambia un encargo tiene un test con
    dos pestañas sobre el mismo encargo. `[revisión]`

**Ticket 2**

**Base de datos · E1-1.2 · Guardar la fecha de comienzo**
(Funcionalidad · Persistencia · talla S · riesgo medio)

- **Punto de partida:** el esquema está en su versión 1 y guarda de cada encargo el
  número, el cliente, el proyecto y el estado, sin la fecha de comienzo, que ya está en
  el modelo lógico ([§3](#3-modelo-de-datos)). Las migraciones están numeradas y se
  aplican al arrancar, cada una en su transacción y con una copia previa de la base de
  datos. Cada escritura llega al disco antes de volver
  ([ADR-0016](docs/architecture/adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md)).
- **Entrega:** la fecha de comienzo se guarda y se recupera, también tras un cierre
  forzado y en una base de datos que ya existía antes del cambio.
- **Alcance técnico previsto** (orientativo; lo fija el cambio de OpenSpec):
  - `persistence/migrations.py`: la migración 2 añade la fecha de comienzo a los
    encargos, que puede quedar vacía. Las bases de datos en versión 1 pasan a la 2, con
    copia previa.
  - `sqlite_repository.py` y `memory_repository.py` guardan y leen la fecha en `add`,
    `save`, `get` y `list_jobs`.
  - Tests en `test_migrations.py` (desde la versión 1), `test_job_repository.py` (con los
    dos repositorios) y `test_durability.py` (cierre forzado con la fecha).
- **Cierra:** CA-9 «El encargo se conserva aunque la herramienta se cierre de golpe».
- **Contribuye a:** CA-1.
- **Depende de:** E1-1.1.
- **Nota de riesgo:** que la fecha se guarde al crear y no al guardar un cambio, o al
  revés. No se notaría hasta reiniciar. Cubrirlo con el test de cierre forzado con la
  fecha y con los tests del repositorio para crear y para guardar. La migración es
  difícil de deshacer, pero aún no hay encargos reales.
- **Definición de terminado, además de la común:**
  - **C-DAT-1** Un cambio de esquema es una migración nueva y numerada, nunca la edición
    de una existente, con un test que migra desde la versión anterior y comprueba la copia
    previa. `[revisión]`
  - **C-DAT-2** Cada método nuevo o modificado del repositorio pasa los mismos tests con
    el repositorio en memoria y con SQLite. `[revisión]`

**Ticket 3**

**Frontend · E1-1.3 · Crear el encargo con los tres datos desde la pantalla**
(Funcionalidad · Interfaz · talla L · riesgo medio)

- **Punto de partida:** la página de inicio tiene un formulario con un solo dato, el
  cliente, y la lista de encargos. Si guardar falla, la pantalla no dice nada y el error
  solo queda en el registro (AR-5, aplazado de I0 a E1).
- **Entrega:** la pantalla pide cliente, proyecto y fecha de comienzo, enseña el encargo
  creado con su número, y avisa en castellano de una fecha no válida y de que el encargo
  no se ha guardado.
- **Alcance técnico previsto** (orientativo; lo fija el cambio de OpenSpec):
  - `ui/new_job_form.py` pide el cliente, el proyecto y la fecha de comienzo (con un
    calendario, si es viable) y se los pasa a `OpenJobs.create`.
  - Al crear, enseña el encargo con su número y sus tres datos.
  - Avisa en castellano de una fecha no válida y de que no se ha podido guardar. Hoy el
    error de SQLite solo queda en el registro (AR-5).
  - Tests en `tests/ui/test_home_page.py` con la fixture `user`, incluido el directorio
    de datos sin permiso de escritura.
- **Cierra:** CA-1 «El encargo se crea con los tres datos», CA-2 «El diseñador ve el
  número que le corresponde al crearlo», CA-3 «Se puede crear solo con el cliente», CA-4
  «Se puede crear sin ningún dato», CA-5 «Un dato de solo espacios cuenta como vacío»,
  CA-10 «Si no se puede guardar, se avisa», CA-12 «Una fecha no válida no se acepta» y
  CA-13 «Se acepta una fecha anterior a hoy».
- **Contribuye a:** CA-9.
- **Depende de:**
  - E1-1.1;
  - la guía de interfaz: el aspecto común de las pantallas y sus patrones (formularios,
    avisos, fechas, tablas) y los componentes compartidos. Será un documento en `docs/`
    que se escribirá después de esta entrega, antes del cambio de OpenSpec de E1-1;
  - E1-1.2, solo para cerrar.
- **Talla:** se prefiere un calendario para la fecha si no complica demasiado la
  implementación; con él, podría bajar a M.
- **Nota de riesgo:** que la primera pantalla real haya que rehacerla al aplicar la guía
  de interfaz, y que un fallo al guardar deje el formulario como si hubiera ido bien
  (AR-5). Hacer la guía antes y probar el directorio sin escritura.
- **Definición de terminado, además de la común:**
  - **C-UI-1** Los textos que ve el usuario están en castellano, y los importes y las
    fechas, como «1.234,56 €» y «dd/mm/aaaa». `[revisión]`
  - **C-UI-2** Cada pantalla o componente nuevo tiene un test en `tests/ui` con la
    fixture `user` de NiceGUI. `[revisión]`
  - **C-UI-3** Las pantallas que toca el ticket se usan a 1366 × 768 sin desplazamiento
    horizontal. `[manual]`
  - Se quita del README de E1 la nota «Pendiente de I0» de AR-5, que recoge CA-10.
    *(propia)*

---

## 7. Pull Requests

Cada ticket es una rama corta que vuelve a `main` por pull request, con la integración
continua en verde, y se fusiona sin aplastar los commits. En los tickets de código, la
rama empieza con un commit que contiene el cambio de OpenSpec completo, sigue con un
commit por tarea y termina archivando el cambio. Así fue en I0-T2
([PR #8](https://github.com/albertojimenezramiro/contractmaker/pull/8)). Desde E1, cada
historia es un cambio de OpenSpec y cada ticket, un PR con su grupo de tareas; el último
archiva el cambio.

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

**[#9 · I0-T3 · Comprobaciones manuales y mediciones](https://github.com/albertojimenezramiro/contractmaker/pull/9)**
(8 commits)

Cierra la iteración 0 con lo que los tests no cubren (ADR-0010): la hoja de mediciones
de los RNF y las comprobaciones hechas a mano, como abrir la herramienta desde un móvil
con wifi y con datos para comprobar RNF-8.

**Pull Request 3**

**[#10 · Historias de usuario y criterios de aceptación de E1](https://github.com/albertojimenezramiro/contractmaker/pull/10)**
(10 commits)

Solo documentación: las cinco historias de E1 con sus 51 criterios de aceptación, y
los cambios que provocaron en el PRD (RF-43, sobre las fechas de comienzo válidas, y
otras reglas descubiertas al escribir los criterios).
