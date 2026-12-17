# Revisión adversarial · e1-1-create-job · E1-1.3

**Fecha:** 17/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 1 Major, 2 Minor)

Revisión del ticket E1-1.3 (grupo 4 de `tasks.md`), el último de la historia. El Major y
los dos Minor están resueltos; el cambio se puede archivar y el ticket puede ir a pull
request.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | Desmarcar el día en el calendario deja el formulario sin respuesta | Arreglado (809e328) |
| AR-2 | Minor | Confirmado | Nada comprueba que la pantalla capture solo `JobNotSavedError` | Arreglado (7794c28) |
| AR-3 | Minor | Confirmado | La guía de interfaz no recoge los estados nuevos de `NewJobForm` | Arreglado (4ae2aec) |

**Clasificación:** «Confirmado», la evidencia es real y el fallo plausible; «Dudoso», la
evidencia es real, pero el fallo depende de algo que no está escrito en el cambio de
OpenSpec, el PRD o un ADR. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-1.3-create-job-screen`; cambio `openspec/changes/e1-1-create-job`; ticket
  E1-1.3 de `docs/backlog/E1-crear-encargo/E1-1-crear-un-encargo.md`.
- Rango revisado: `be54148..15f1583`. Los números de línea de este informe son los de
  `15f1583`.
- Solo el grupo 4 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `15f1583` | Verde: Ruff sin avisos, 276 tests, cobertura del 100 %, prueba de humo con 200 y 400 en HTTP y WebSocket, y la imagen de producción sin `/app/dev` |
| Un test de prueba que elige el 05/02/2027 en el calendario, lo desmarca (`set_value(None)`) y pulsa «Crear encargo» | `AttributeError: 'NoneType' object has no attribute 'strip'` en `parse_date`; no se crea nada y no sale ningún aviso. Reproducido también al filtrar los hallazgos |
| 7 mutantes en un worktree temporal, con `pytest` en la imagen de test | 5 mueren y 2 sobreviven, uno de ellos equivalente |
| `git worktree list` al terminar | El worktree y las imágenes temporales están borrados |

## Hallazgos

### AR-1 · Desmarcar el día en el calendario deja el formulario sin respuesta (Major, confirmado)

- **Evidencia:** `contractmaker/ui/base.py:52` enlaza el calendario con el campo sin la
  prop `no-unset`, y `base.py:57` devolvía el valor del campo tal cual. En el calendario
  de Quasar, pulsar otra vez el día elegido lo desmarca y envía `null`; `parse_date`
  (`contractmaker/domain/formats.py:19`) recibe `None` y falla al crear
  (`new_job_form.py:45`) y al salir del campo (`:66`).
- **Fallo:** el diseñador elige el 05/02/2027, abre el calendario para comprobarlo y
  pulsa el mismo día. El campo se vacía y «Crear encargo» deja de responder sin decir
  nada, aunque una fecha vacía es válida. Es el fallo silencioso que CA-10 quiere
  evitar.
- **Arreglo:** `809e328` hace que `DateField.text` devuelva `""` cuando el valor es
  `None`, así que desmarcar el día sigue siendo una forma de vaciar la fecha. Un test
  elige un día, lo desmarca, sale del campo y crea el encargo sin fecha y sin error.

### AR-2 · Nada comprueba que la pantalla capture solo `JobNotSavedError` (Minor, confirmado)

- **Evidencia:** con el mutante `except JobNotSavedError` → `except Exception`
  (`contractmaker/ui/new_job_form.py:50`), los 276 tests siguen en verde. La decisión 3
  dice que la pantalla captura solo `JobNotSavedError`.
- **Fallo:** un error de programación se presentaría como «Comprueba que se puede
  escribir en el directorio de datos», una causa falsa, y quedaría en el registro como
  `WARNING`.
- **Arreglo:** `7794c28` añade un test en el que `add()` lanza otro error: el aviso «no
  guardado» no aparece y el error sale como `ERROR`. Comprobado: el mutante muere.

### AR-3 · La guía de interfaz no recoge los estados nuevos de `NewJobForm` (Minor, confirmado)

- **Evidencia:** `docs/interfaz.md:131` decía que `NewJobForm` solo tiene el estado
  «vacío»; el docstring y el catálogo ya tienen «fecha no válida» y «no guardado».
- **Fallo:** quien revise C-UI-6 o haga un ticket posterior a partir de la guía no sabría
  que esos dos estados existen.
- **Arreglo:** `4ae2aec` añade los dos estados a la fila de `NewJobForm`, con el texto
  que aprobó el usuario.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Quitar `apply_theme()` de `setup()` | `contractmaker/app.py` | Sí | Muere |
| `except JobNotSavedError` → `except Exception` | `new_job_form.py:50` | Sí | Sobrevivía; muere tras `7794c28` (AR-2) |
| No ocultar el aviso tras crear con éxito | `new_job_form.py` | Sí | Muere |
| Quitar la validación al salir del campo | `base.py:49` | Sí | Muere |
| Quitar `hide_error()` al leer la fecha | `new_job_form.py` | Sí | Sobrevive, equivalente: NiceGUI ya borra el error cuando cambia el valor del campo |
| `Notice` siempre con `bg-warning` | `base.py` | Sí | Muere |
| Crear sin fecha cuando la fecha no vale | `new_job_form.py` | Sí | Muere |
| Intercambiar cliente y proyecto | `new_job_form.py` | No | Razonado: muere |
| No vaciar la fecha tras crear | `new_job_form.py` | No | Razonado: muere |
| Quitar el registro del fallo | `new_job_form.py` | No | Razonado: muere |
| Cambiar el texto del aviso | `new_job_form.py` | No | Razonado: muere |

## Descartados

Ninguno.

## Lo que se intentó refutar y resistió

- **Especificación contra código:** CA-1 a CA-5, CA-10, CA-12, CA-13, el aviso al salir
  del campo y el formulario vacío tras crear tienen cada uno un test que comprueba la
  base de datos y la lista; CA-2, la notificación.
- **Tema:** el test de la página de inicio mata el mutante que quita el tema; `DateField`
  tiene el aspecto de los demás campos; los avisos usan nombres semánticos.
- **Catálogo:** los estados nuevos están en el catálogo y en los docstrings, y el test
  los abre.
- **Durabilidad:** un fallo al crear no deja el encargo abierto ni en la lista.
- **Bloqueo (RF-40) y concurrencia:** no hay caminos nuevos que cambien un encargo
  existente; cada pestaña tiene su formulario y los números los da `OpenJobs`.
- **Acceso local:** el filtro de `Host` sigue antes del tema y la prueba de humo pasa.
- **Fechas y formatos:** día/mes siempre, la máscara y el calendario con su test, el
  calendario en castellano y los textos visibles en castellano.
- **Privacidad y reglas del proyecto:** no hay datos personales; la interfaz no importa
  la persistencia; el glosario, las anotaciones y las citas de los tests se respetan.
