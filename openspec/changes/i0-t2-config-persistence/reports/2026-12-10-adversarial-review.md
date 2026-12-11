# Revisión adversarial · i0-t2-config-persistence

**Fecha:** 10/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 5 Major, 2 Minor,
1 Question)

Con este veredicto solo se archiva si el usuario acepta cada Major. Recomendación al
guardar el informe: no archivar todavía y arreglar al menos AR-1, AR-2 y AR-3.

| Id | Gravedad | Clasificación | Qué pasa | Recomendación | Estado |
|---|---|---|---|---|---|
| AR-1 | Major | Confirmado | La configuración propia puede ignorarse sin aviso | Arreglar | Arreglado (4c60e37) |
| AR-2 | Major | Confirmado | Un apagón puede perder el último cambio guardado | Arreglar | Arreglado (4ce1076, ADR-0016) |
| AR-3 | Major | Confirmado | Ningún test aplica dos migraciones seguidas | Arreglar | Arreglado (57c66da) |
| AR-4 | Major | Confirmado | `start.sh` no tiene tests | Arreglar | Arreglado (9efcdd9) |
| AR-5 | Major | Dudoso | Los errores de base de datos salen como error de Python | Arreglar el arranque | Arreglado (d1cdc8c, 81f6fe2); el guardado desde la pantalla, aplazado a E1 |
| AR-6 | Minor | Dudoso | Una `firma.png` vacía se acepta | Dejar para E3 | Aplazado (E3) |
| AR-7 | Minor | Confirmado | Falta el test de `CONTRACTMAKER_DATA_DIR` vacío | Arreglar | Arreglado (9160630) |
| AR-8 | Question | Dudoso | El catálogo admite órdenes y categorías repetidas | Decidir antes de E1 | Arreglado (b71ba7e; también los tipos de entregable repetidos) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible; «Dudoso», la
evidencia es real, pero el fallo depende de algo que no está escrito en el cambio de
OpenSpec, el PRD o un ADR. No se descartó ningún hallazgo.

## Cómo tratar los hallazgos desde una sesión nueva

**Punto de partida**

- Rama `i0/t2-config-persistence`; cambio `openspec/changes/i0-t2-config-persistence`;
  ticket `docs/backlog/I0-esqueleto-andante/tickets/I0-T2-configuracion-persistencia-calculo-pantalla.md`.
- Las 14 tareas de `tasks.md` están hechas y `/openspec-verify-change` ya se pasó.
- Rango revisado: `0d13fa4..ded2126`. Los números de línea de este informe son los de
  `ded2126`.
- No se ha hecho push. El push, el pull request y la fusión los hace el usuario.

**Normas de trabajo** (además de `CLAUDE.md`)

- Un hallazgo cada vez: explicarlo, proponer y esperar la decisión del usuario.
- Nada se escribe en un documento (spec, design, ADR, backlog, README, `CLAUDE.md`) sin
  enseñar antes el texto y que lo apruebe.
- En el código, primero el test y verlo fallar. `./tests.sh` en verde y un commit por
  hallazgo (`fix(I0-T2): …` o `test(I0-T2): …`), cuando el usuario lo pida.
- Al cerrar cada uno, actualizar su «Estado» en la tabla: «Arreglado (commit)»,
  «Aceptado (motivo)» o «Aplazado (destino)».
- Los tests dentro de Docker corren como **root**: un `chmod` no impide leer ni
  escribir.
- Para ver un test en rojo cuando Ruff para antes: `.venv/bin/pytest <ruta> --no-cov`.

**Al terminar:** `/openspec-archive-change`; actualizar en el ticket la ruta de «Cambio de
OpenSpec» a la del cambio archivado; y el pull request.

**Orden propuesto:** AR-1 a AR-5 (los Major), y después AR-7, AR-8 y AR-6.

## Evidencia ejecutada

| Qué | Resultado |
|---|---|
| `./tests.sh` sobre `ded2126` | Verde: Ruff, 128 tests, cobertura 100 % (442 sentencias) y prueba de humo (200 / 400, HTTP y WebSocket) |
| Sondas al cargador en la imagen de producción, repetidas al filtrar | Reproducen AR-1, AR-5, AR-6 y AR-8 |
| Arranque con base de datos corrupta y con el directorio de datos sin escritura | Error de Python de `sqlite3`, código 1 |
| `config-sample/catalogos.toml` contra las plantillas `.ods` y `.odt` | Textos y tarifas coinciden |
| Mutantes en un worktree temporal, ya borrado | Ver «Mutantes»; el repositorio quedó limpio |
| Texto literal de `https://www.sqlite.org/pragma.html`, leído al filtrar | Confirma AR-2 |

## Hallazgos

### AR-1 · La configuración propia puede ignorarse sin aviso (Major, confirmado)

**Evidencia:** `contractmaker/configuration/loader.py:73-78` (`_block_dir`). Arrancan con
los datos, la firma y las tarifas de ejemplo, sin ningún `AVISO`:

- un directorio propio que no existe;
- un fichero mal escrito (`diseñador.toml`);
- un directorio sin permiso de paso, aunque tenga `disenador.toml` y `firma.png`:
  `Path.exists()` devuelve `False` en Python 3.14 en lugar de fallar.

**Escenario de fallo:** `CONTRACTMAKER_CONFIG_DIR` apunta a `~/contractmaker` en lugar de
`~/contractmaker/config`, o el nombre está mal escrito, y se prepara una oferta con el
IBAN ficticio. Solo queda una línea `INFO` en el registro. El tercer caso incumple «Si el
directorio propio tiene `disenador.toml`, MUST usarse ese fichero»
(`specs/configuration/spec.md`). Con `start.sh`, un directorio que no existe ya se
rechaza; el caso de permisos solo se daría con acceso por un grupo suplementario
(razonado, no ejecutado).

**Reproducir:**

```sh
docker build --quiet --tag contractmaker .
docker run --rm -i --user 54321:54321 contractmaker python - <<'EOF'
import os, pathlib
from contractmaker.configuration.loader import load_configuration
sample = pathlib.Path("/app/config-sample")
def show(label, own):
    c = load_configuration(own, sample)
    print(label, "->", c.designer.name, c.warnings)
show("missing dir", pathlib.Path("/tmp/nope"))
own = pathlib.Path("/tmp/own"); own.mkdir()
(own / "disenador.toml").write_text('nombre = "Propio"\nemail = "p@example.org"\niban = "ES11"\n')
os.chmod(own, 0o600)
show("no search permission", own)
EOF
```

**Arreglo propuesto**

1. Si se indica un directorio propio que no es un directorio o no se puede leer, no
   arrancar, con el mensaje en castellano.
2. Tratar como ausente solo `FileNotFoundError`; cualquier otro `OSError` es un error. El
   enlace roto sigue contando como presente (ya está en `design.md`).
3. Con directorio propio indicado, un `AVISO` por cada bloque que cae al ejemplo («no hay
   `catalogos.toml` en …: se usa el de ejemplo»).

**Ojo:** el punto 3 obliga a cambiar tests que hoy esperan cero avisos
(`test_only_own_designer_data`, `test_empty_own_directory_uses_the_sample`, que compara
la `Configuration` entera, y revisar `test_only_own_catalog`). Un directorio propio con
un solo bloque es válido y debe seguir arrancando. Para probar los permisos hay que
simular el `PermissionError`, porque los tests corren como root.

**Ficheros:** `loader.py`, `tests/integration/test_configuration.py`; con aprobación,
`specs/configuration/spec.md`, `design.md` y el README («Configuración propia»).

### AR-2 · Un apagón puede perder el último cambio guardado (Major, confirmado)

**Evidencia:** `contractmaker/persistence/sqlite_repository.py:43`
(`PRAGMA synchronous=FULL` con `journal_mode=DELETE`) y su docstring (línea 34), que
afirma que el cambio está en disco al volver la llamada. La documentación de SQLite
(`pragma.html#pragma_synchronous`) dice: «FULL is not necessarily durable across a power
loss in rollback mode, so if durability is desired, it is best to set the synchronous
mode to EXTRA» y «it is possible that a single transaction that commits right before a
power loss might get rolled back upon reboot. The database will not go corrupt».

**Escenario de fallo:** se crea un encargo, se ve en la lista y el equipo se apaga; al
volver puede no estar. RNF-7 pide 0 cambios confirmados perdidos y nombra el apagado del
equipo. El test con `SIGKILL` no puede detectarlo, porque la caché del sistema operativo
sobrevive al proceso.

**Origen:** el código cumple ADR-0014; el fallo está en la decisión, que apoyó
`synchronous=FULL` en que evita la corrupción, que no es lo mismo que la durabilidad.

**Arreglo propuesto**

1. ADR-0016, que reemplaza a ADR-0014: la misma decisión, con `synchronous=EXTRA`. Un ADR
   aceptado no se edita: en ADR-0014 solo cambia el estado a «Reemplazado por ADR-0016».
2. `PRAGMA synchronous=EXTRA`, corregir el docstring y cambiar
   `test_database_uses_the_classic_journal_and_full_synchronous`: hoy espera `(2,)`,
   `EXTRA` es `3`, y conviene que el nombre deje de decir `full`.
3. Actualizar las referencias: `docs/architecture/decisions.md` (fila D-5 y su nota
   histórica), `docs/architecture/c4.md`, `CLAUDE.md` (stack, «ADR-0014»), `design.md`
   (apartado SQLite) y, si procede, el README y los tickets de I0. `proposal.md` y
   `tasks.md` nombran `synchronous=FULL` como historia del cambio.

No hay forma de probar un corte de luz en los tests; el test solo comprueba el ajuste.
Aceptar el riesgo contradiría RNF-7.

### AR-3 · Ningún test aplica dos migraciones seguidas (Major, confirmado)

**Evidencia:** `contractmaker/persistence/migrations.py:64` y `:66`. Todos los tests de
`tests/integration/test_migrations.py` tienen como mucho una migración pendiente.
Sobreviven los mutantes M1 y M8. El requisito dice «SHALL aplicarse en orden cada
migración pendiente».

**Escenario de fallo:** E1 y E2 añaden las migraciones 2 y 3; una regresión que aplique
solo la primera dejaría la base a medias sin que ningún test avise.

**Arreglo propuesto (solo tests):** dos tests con migraciones de prueba que dejen rastro
del orden, por ejemplo la segunda usando la columna que crea la primera:

- desde la versión 0 (base nueva abierta con `sqlite3.connect`, sin
  `SqliteJobRepository`), con `(*MIGRATIONS, a, b)`: versión final 3 y sin copia;
- desde la versión 1 con encargos (fixture `connection`), con `(*MIGRATIONS, a, b)`:
  versión 3, una sola copia, en versión 1, y los encargos conservados.

Comprobar que matan M1 y M8.

### AR-4 · `start.sh` no tiene tests (Major, confirmado)

**Evidencia:** `start.sh:54` (montaje `:ro`) y `:66`
(`--env CONTRACTMAKER_DATA_DIR=/data`). Sobreviven M2 y M3. Los tres scenarios de
`specs/app-startup/spec.md` solo se comprobaron a mano, una vez (tabla «Verificación
manual» del ticket).

**Escenario de fallo:** un cambio posterior pierde la línea 66, cada arranque pasa a modo
de demostración y los encargos se borran al parar (RNF-7). La única señal es el aviso en
pantalla.

**A favor de aceptarlo:** la tarea 5.1 preveía verificarlo a mano. `design.md` solo
declara manuales el propietario de la base de datos y el montaje en solo lectura.

**Arreglo propuesto:** un test en `tests/integration/` que ejecute `sh start.sh` con un
`docker` falso al principio del `PATH` que guarde sus argumentos. Comprobar `--env` de
datos, el montaje `:ro` y su `--env` cuando hay directorio propio (también con espacios en
la ruta), que no se montan sin él, y que se para sin crear nada si el directorio no
existe. La etapa `test` del `Dockerfile` no copia `start.sh`: hay que añadirlo. Pasar
`CONTRACTMAKER_DATA_DIR` y `CONTRACTMAKER_OUTPUT_DIR` temporales para no crear `datos/` ni
`salida/`.

**Alternativa:** un paso en `tests.sh`, en el equipo, como propuso el revisor. **Con
aprobación:** actualizar «Goals» de `design.md`.

### AR-5 · Los errores de base de datos salen como error de Python (Major, dudoso)

**Evidencia:** `main.py:34-40` solo captura `SchemaTooNewError`. Con un fichero corrupto
sale `sqlite3.DatabaseError: file is not a database`; con el directorio sin escritura,
`sqlite3.OperationalError: unable to open database file`. Código 1 y sin pérdida de datos.

**Escenario de fallo:** `datos/` queda de root (tras un `sudo ./start.sh`) o el fichero se
corrompe, y el diseñador ve una traza que no entiende.

**Por qué es dudoso:** ninguna spec ni ADR pide estos mensajes; RNF-10 habla de la
interfaz y del PDF. En la verificación se propuso dejarlo para E1; el usuario no lo ha
decidido.

**Reproducir:**

```sh
docker run --rm contractmaker sh -c 'mkdir /tmp/d; echo junk > /tmp/d/contractmaker.sqlite3; CONTRACTMAKER_DATA_DIR=/tmp/d python main.py'
```

**Arreglo propuesto:** que la capa de persistencia convierta `sqlite3.Error` y `OSError`
al abrir en una excepción propia (`sqlite3` solo se importa en persistencia), y que
`main.py` salga con un mensaje en castellano que nombre el fichero. Tests en
`tests/integration/test_startup.py`: fichero corrupto y, para el de apertura, un
`CONTRACTMAKER_DATA_DIR` que sea un fichero (como root, `chmod` no sirve). Con aprobación,
un requisito en `specs/job-storage/spec.md`.

**Casos relacionados, de menor interés**

- Un `catalogos.toml` con un entero de 5000 cifras (`ValueError`) o arrays muy anidados
  (`RecursionError`) sale como error de Python, y ahí sí hay un MUST: «Mensajes de error
  comprensibles». Muy improbable. Se capturaría en `_TomlFile._parse`, después de
  `TOMLDecodeError`, que es subclase de `ValueError`.
- Si `create` falla en `contractmaker/ui/new_job_form.py:23` (disco lleno), la pantalla no
  dice nada (razonado, no ejecutado). Recomendado para E1.

### AR-6 · Una `firma.png` vacía se acepta como firma (Minor, dudoso)

**Evidencia:** `contractmaker/configuration/loader.py:174-180` (`_read_signature`). Con un
fichero de 0 bytes, `signature == b""` y no hay avisos.

**Escenario de fallo:** una copia truncada; como `signature` no es `None`, E3 podría
generar un contrato sin firma (RF-30).

**Por qué es dudoso:** ninguna spec ni ADR pide validar la imagen.

**Opciones:** (a) recomendada: dejarlo para E3, anotándolo en
`docs/backlog/E3-generar-contrato-pdf/README.md` (con aprobación); (b) comprobar ya la
cabecera `\x89PNG\r\n\x1a\n` y dar error o el mismo aviso que sin firma. Con (b), varios
tests usan firmas falsas como `b"own signature"` y habría que cambiarlas.

### AR-7 · Falta el test de `CONTRACTMAKER_DATA_DIR` vacío (Minor, confirmado)

**Evidencia:** `main.py:49` (`demo_mode=not data_dir`). El mutante
`demo_mode=data_dir is None` sobrevive (M4). El código actual es correcto.

**Escenario de fallo:** con ese cambio y la variable definida pero vacía, la base va a un
directorio temporal y no aparece el aviso.

**Arreglo propuesto (solo tests):** en `tests/ui/test_demo_mode.py`, parametrizar el
fixture `data_dir` para probar la variable ausente y vacía.

### AR-8 · El catálogo admite órdenes y categorías repetidas (Question, dudoso)

**Evidencia:** `contractmaker/configuration/loader.py` (`_read_categories` y
`_read_deliverable_types`). Cargan sin error: la `"140-100"` repetida en
`ordenes_habituales`, `ordenes_habituales = []` y dos categorías con el código `140`.

**Escenario de fallo:** en E1, al añadir ese entregable, la orden entraría dos veces y
podría estimarse y cobrarse doble.

**Por qué es dudoso:** ADR-0009 solo pide que no se repitan los códigos de orden.

**Arreglo propuesto:** rechazar la categoría repetida y la orden habitual repetida; seguir
admitiendo la lista vacía. Tests en
`test_wrong_content_says_which_file_which_element_and_what`; con aprobación, ampliar
«Validación al arrancar» en `specs/configuration/spec.md`. ADR-0009 no se edita.

## Mutantes

Para repetir uno: `git worktree add <dir> HEAD`, aplicar el cambio, `./tests.sh` dentro y
`git worktree remove --force <dir>`.

| Id | Cambio | Dónde | Ejecutado | Estado |
|---|---|---|---|---|
| M1 | `migrations[version:]` → `migrations[version : version + 1]` | `migrations.py:66` | Sí | Superviviente (AR-3) |
| M2 | Quitar `--env CONTRACTMAKER_DATA_DIR=/data` | `start.sh:66` | Sí | Sin cobertura, sobrevive (AR-4) |
| M3 | Montar `/config` sin `:ro` | `start.sh:54` | Sí | Sin cobertura, sobrevive (AR-4) |
| M4 | `demo_mode=data_dir is None` | `main.py:49` | Sí | Superviviente (AR-7) |
| M5 | Aceptar listas vacías en el catálogo | `loader.py`, `tables` | Sí | Muerto |
| M6 | Sin la trampa en el contexto actual | `calculation.py` | Sí | Muerto |
| M7 | Año del reloj en UTC en lugar del de España | `open_jobs.py` | Sí | Muerto |
| M8 | Copiar solo si falta exactamente una migración | `migrations.py:64` | Sí | Superviviente (AR-3) |
| M9 | `synchronous=OFF` | `sqlite_repository.py:43` | Sí | Muerto, solo por el test que lee el PRAGMA |
| — | Quitar `app.on_shutdown(repository.close)` | `main.py` | No (razonado) | Equivalente (autocommit) |

## Descartados

Ninguno.

## Lo que se intentó refutar y resistió

- **Dinero:** no hay `float` en el dominio ni en la carga; el único redondeo es
  `round_to_cent` con `ROUND_HALF_UP`; los decimales ocultos y las cantidades enormes se
  rechazan.
- **Fechas y número de contrato:** `Europe/Madrid` explícito, rechazo de instantes sin
  zona y cambio de año probado.
- **Bloqueo (RF-40):** atributos de solo lectura y ningún camino de la interfaz modifica
  un encargo bloqueado.
- **Concurrencia:** `get`, `create` y `list_jobs` comparten instancia y todo corre en el
  bucle de eventos (razonado).
- **Acceso local:** la prueba de humo da 400 a un `Host` ajeno en HTTP y WebSocket.
- **Migraciones con una sola pendiente:** copia previa, una transacción por migración y
  rechazo de versiones posteriores.
- **Catálogo de ejemplo:** las 12 órdenes, sus tarifas, el entregable y los dos tipos de
  documentación coinciden con las plantillas.
- **Privacidad:** solo emails `example.com` y `example.org`, IBAN ficticios y una firma
  que es un garabato.
- **Reglas del proyecto:** el dominio no importa interfaz ni persistencia, los
  identificadores siguen el glosario, hay anotaciones de tipo y los tests citan RF, RNF o
  ADR.
- **Interfaz:** textos en castellano y la tabla muestra todas las filas, sin paginar.
