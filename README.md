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

## Documentación

- Producto: `docs/prd/prd.md` y el glosario, `docs/glossary.md`.
- Arquitectura: `docs/architecture/decisions.md` y sus ADR en `docs/architecture/adr/`.
- Entrega: `docs/backlog/README.md`.
