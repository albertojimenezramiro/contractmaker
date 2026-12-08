# ContractMaker

Herramienta local para que un estudio de renders arquitectónicos (3DMagister, marca
ficticia) prepare ofertas: estima los entregables por órdenes de trabajo, calcula
importes, IVA, pagos y plazos, y genera el contrato en PDF firmado. Proyecto final del
máster IA4Devs.

> Estado: esqueleto técnico (I0). La herramienta arranca y muestra la página de inicio;
> las funciones llegan con las épicas E1 a E6 (`docs/backlog/README.md`).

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
