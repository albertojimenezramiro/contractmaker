# ContractMaker

Herramienta local para que un estudio de renders arquitectónicos (3DMagister, marca
ficticia) prepare ofertas: estima los entregables por órdenes de trabajo, calcula
importes, IVA, pagos y plazos, y genera el contrato en PDF firmado. Proyecto final del
máster IA4Devs.

## Dónde está cada cosa

- Producto: `docs/prd/prd.md` (manda en qué hace el producto), `docs/glossary.md`
  (manda en qué significa cada término).
- Arquitectura: `docs/architecture/decisions.md` (mapa de decisiones) y sus ADR en
  `docs/architecture/adr/`; hallazgos en `docs/architecture/hallazgos-decisiones.md`.
- Interfaz: `docs/interfaz.md` (guía de interfaz: tema, piezas, patrones, tono y cómo se
  prueba).
- Entrega: `docs/backlog/README.md` (orden de entrega). I0 e I1 son habilitadores;
  E1 a E6 son épicas.
- Definición de terminado: `docs/definition-of-done.md`. Un ticket está terminado cuando
  cumple las condiciones del proyecto, las de su naturaleza, las de sus capas y las
  propias.
- Arnés: `harness/` es una copia de consulta de los plugins; no se carga.

## Reglas de documentación

- Toda la documentación va en castellano; el código, en inglés (ver «Estilo de código»).
- `docs/vision.md` y `docs/prd/draft-scope.md` no se editan nunca.
- Los ids (`RF-n`, `RNF-n`, `H-n`, `D-n`, `ADR-n`…) son estables: no se renumeran ni se
  reutilizan.
- Los ADR aceptados no se editan, salvo su estado; si algo cambia, se escribe uno nuevo
  que lo reemplaza.
- No se escribe en un documento de producto, de arquitectura, de interfaz o del backlog
  nada que no haya aprobado el usuario. Los registros de un cambio de OpenSpec (las notas
  de las tareas, los informes de revisión y lo que `design.md` recoja de una decisión ya
  tomada en la conversación) los escribe el agente, y el usuario los revisa en el pull
  request.
- Nunca entran en el repositorio la firma, el IBAN ni el email personal reales del
  diseñador; solo los de ejemplo.

## Stack y convenciones

Cada punto remite a su ADR; si hay duda, manda el ADR.

- Python 3.14 con NiceGUI, en un solo proceso con interfaz, dominio y persistencia
  separados; el dominio no depende de la interfaz ni de la persistencia (ADR-0003,
  ADR-0004).
- El código va en inglés; la traducción de cada término del dominio está en el
  glosario («En código»). No se traduce sobre la marcha.
- Horas, tarifas e importes son `Decimal`, nunca `float`; solo el módulo de cálculo del
  dominio redondea (ADR-0012).
- SQLite con `sqlite3` detrás de un repositorio; los totales los calcula el dominio
  (ADR-0016).
- Configuración en TOML (ADR-0009). Arranque con el script de arranque (ADR-0015).
- Tests con pytest en tres niveles (`tests/domain`, `tests/integration`,
  `tests/ui`) y, aparte, una capa con navegador real en `tests/browser` (ADR-0021);
  cada test cita en su nombre o docstring el RF o RNF que prueba, o el ADR si es un
  test técnico que no prueba ningún RF (ADR-0010). Lint y formato con Ruff
  (ADR-0011).
- Ante una duda sobre la API de NiceGUI, se consulta la guía que trae el paquete
  instalado, que corresponde a nuestra versión:
  `docker run --rm --entrypoint python contractmaker:test -c "import nicegui, pathlib; print((pathlib.Path(nicegui.__file__).parent / 'llms.md').read_text())"`.
  Es una ayuda, no una norma: mandan los ADR, `docs/interfaz.md` y este fichero, y lo
  dudoso se comprueba en el código de la librería.

## Estilo de código

- **Idioma:** todo lo que va en ficheros de código está en inglés: identificadores,
  comentarios, docstrings, mensajes de log y la configuración del desarrollador
  (`pyproject.toml`, el workflow, el `Dockerfile`). El castellano queda para la
  documentación de `docs/`, para los textos que ve el usuario en la interfaz y en el PDF
  (RNF-10) y para los ficheros que edita el diseñador (sus datos y los catálogos, con
  sus nombres y claves, como `catalogos.toml` o `tarifa`; ADR-0009), que son contenido
  del producto.
- **Tests:** también en inglés. Los ids de la documentación (`RF-15`, `RNF-2`) se citan
  tal cual (lo comprueba un test; DoD P-2), y un nombre que viene de la documentación o
  de los datos se cita en castellano entre comillas, por ejemplo
  `"Perspectiva peatonal interior"`.
- **Nombres:** PEP 8. Módulos, funciones, métodos y variables en `snake_case`; clases en
  `PascalCase`; constantes en `UPPER_CASE`.
- **Tipos:** anotaciones en todas las funciones y métodos, públicos y privados,
  parámetros y valor de retorno.
- **Clases y funciones:**
  - Dominio rico: una entidad con reglas guarda su estado y hace cumplir sus invariantes,
    y solo se cambia con métodos que hablan el idioma del negocio (`Job` y su bloqueo). Lo
    que un agregado contiene solo se cambia a través de él. Una regla que cruza varios
    agregados va en un servicio (`OpenJobs`).
  - Un dato con estructura o reglas propias es un objeto de valor inmutable, no un `int`
    ni un `str` sueltos. Un dato sin reglas que no cambia es una
    `@dataclass(frozen=True)`.
  - Una clase por cada rol de un patrón (un repositorio, una estrategia) y para un
    algoritmo con pasos y estado; un rol de un solo método, como el reloj, puede ser un
    `Callable`. Las transformaciones sin estado son funciones.
  - Composición antes que herencia.
  - SOLID como guía para repartir el código: cada clase tiene una sola razón para cambiar;
    lo que varía (otra fuente de datos, otra regla) entra como una implementación nueva
    de un rol, no como otra rama de un `if`; una clase depende de roles (`Protocol`) que
    recibe en el constructor, no de las implementaciones que crea, y cada rol pide solo
    lo que usan sus clientes.
- **Formato y lint:** los decide Ruff con la configuración de `pyproject.toml`; no se
  discute ni se ajusta a mano.

## Flujo de trabajo

- Ramas cortas desde `main`, que vuelven por pull request con la integración continua
  en verde.
- Commits solo cuando el usuario los pida. Excepción: al implementar un cambio de
  OpenSpec, el agente hace un commit al terminar cada tarea de `tasks.md`, solo si
  `tests.sh` pasa.
- El push de una rama de trabajo lo hace el agente al terminar cada ticket, después de
  comprobar que el diff no lleva una firma, un IBAN ni un email reales. Nunca a `main`,
  nunca con `--force` y sin borrar ramas remotas. La fusión la hace el usuario.
- Commits pequeños y atómicos: cada uno deja el proyecto funcionando y no necesita el
  siguiente. Los pull requests se fusionan sin aplastar los commits (*merge commit* o
  *rebase and merge*, nunca *squash and merge*).
- **Ramas:** `<tipo>/<descripción>` en inglés, en minúsculas y con guiones. Tipos:
  `e1/`, `e2/`… para el trabajo de una historia del backlog, con la historia al
  principio (`e1/e1-1-create-job`); `i0/` e `i1/` para los tickets de I0 y de I1
  (`i0/t1-skeleton`, `i1/t1-browser-tests`); `harness/` para el arnés y las herramientas;
  `docs/` para la documentación de producto o de arquitectura; `fix/` para una corrección
  suelta; `refactor/` para una refactorización fuera del backlog.
- **Commits:** Conventional Commits en inglés, `<type>(<scope>): <description>`. Tipos:
  `feat`, `fix`, `docs`, `test`, `refactor`, `build`, `ci` y `chore`. El ámbito, si lo
  hay, es el id del ticket: `feat(E1-H2.T1): show the jobs in the list`. En una
  rama de historia, todo commit lleva el ámbito de su ticket, porque es lo que delimita
  cada ticket para la revisión adversarial.
- Las épicas se dividen en historias y las historias en tickets (ids `E1-H2` y
  `E1-H2.T1`; ver el [backlog](docs/backlog/README.md))
  (`/product-backlog:draft-tickets`). Cada historia es un cambio de OpenSpec, con un
  grupo de tareas por ticket. Cada historia va en una rama y un pull request, que se abre
  al terminar el último ticket, con el cambio ya archivado. I0 e I1 no tienen historias:
  cada uno de sus tickets es un cambio, con su rama.
- OpenSpec 2.3 con las skills instaladas en el proyecto (`.agents/skills/`, enlazadas
  desde `.claude/skills/`); se actualizan con `openspec update`. Los artefactos van en
  castellano, pero los encabezados, las palabras clave (`SHALL`, `WHEN`, `THEN`…) y los
  términos de TDD, BDD y SDD se quedan en inglés y con sus mayúsculas
  (`openspec/config.yaml`).
- Al escribir un `design.md`, el agente comprueba cada decisión con los niveles de
  `/arch-decisions:map-decisions` (cuánto cuesta deshacerla y cuántas historias dependen
  de ella). Una decisión no se queda en el `design.md` si contradice o amplía un ADR
  aceptado, resuelve una decisión del mapa, cuesta deshacerla (un formato de datos
  guardados o de los ficheros que edita el diseñador, una dependencia externa) o fija una
  regla que seguirán las historias siguientes: el agente para y propone un ADR con
  `/arch-decisions:make-decision` o, si es un patrón de interfaz, añadirlo a la guía de
  interfaz. Si ninguna sale, el `design.md` lo dice en una línea.
- Al proponer el cambio de una historia (`/openspec-propose` u `/openspec-ff-change`), el
  agente, con los artefactos completos y `openspec validate --strict` en verde, ejecuta
  `/spec-deltas` sin preguntar y presenta su salida al final, detrás del resumen de los
  artefactos: el usuario lee primero `proposal.md`, `design.md` y `tasks.md`, y después
  las diferencias de las specs.
- Al implementar un ticket, el agente encadena estos pasos sin pedir permiso:
  1. `/openspec-apply-change`, con las tareas del grupo del ticket;
  2. `/openspec-verify-change`, sobre ese grupo: el agente arregla lo que no es crítico
     ni deja dudas razonables, con un commit por arreglo, y para si hay algo crítico;
  3. `/adversarial-review`, sobre los commits del ticket (revisión sin contexto, con
     *mutation testing*).

  Después para una vez: presenta los hallazgos de la revisión, que decide el usuario, y
  detrás lo que encontró la verificación y lo que hizo. Con los hallazgos resueltos,
  guarda el informe en el cambio y hace el push. En el último ticket, además,
  `/openspec-archive-change` y el pull request de la historia. Con un veredicto FAIL no
  se pasa al ticket siguiente, ni se archiva, ni se abre el pull request. El ticket está
  terminado cuando cumple su definición de terminado.
- Si, con un cambio de OpenSpec en implementación y antes de archivarlo, el usuario pide
  algo que cambia lo que el cambio debe hacer (un caso nuevo, un criterio que estaba
  mal, otro comportamiento), el agente actualiza primero los artefactos con
  `/openspec-update-change` y le presenta el resultado con `/spec-deltas`. Las tareas
  nuevas van en el grupo de su ticket, antes de sus tareas de verificación, y no en una
  lista de arreglos al final. El código viene después, como cualquier otra tarea. Un
  arreglo que solo hace que el código cumpla lo que ya dicen las specs (los de la
  verificación o la revisión adversarial) no toca los artefactos.
- Cada cosa se registra en un solo sitio: la comprobación a mano y la definición de
  terminado, en las notas de la última tarea del ticket; la revisión adversarial, en su
  informe. El pull request remite a ellos y cuenta solo qué entrega y qué criterios
  cierra.

## Comandos

- Arrancar: `./start.sh` (en `http://localhost:8080`; los directorios de datos y de
  salida se cambian con `CONTRACTMAKER_DATA_DIR` y `CONTRACTMAKER_OUTPUT_DIR`).
- Lint, formato, tests y prueba de humo, dentro de Docker: `./tests.sh`. Los argumentos
  pasan a pytest, por ejemplo `./tests.sh tests/domain`.
- Tests con navegador real (Playwright), dentro de Docker: `./tests-browser.sh`. No los
  ejecuta `./tests.sh`; los argumentos pasan a pytest (ADR-0021).
- Catálogo de estados: `./components.sh` (en `http://localhost:8081`, con datos fijos;
  ADR-0017).
- Imágenes de un *worktree*: cada uno tiene sus etiquetas, así que varios pueden pasar los
  tests a la vez. Un `docker run` a mano usa la suya
  (`(. ./docker-build.sh && worktree_image . contractmaker:test)`) con `--rm --init`. Los
  scripts borran las que ya no sirven; al borrar un *worktree*, desde otro,
  `(. ./docker-build.sh && remove_stale_images .)`.
