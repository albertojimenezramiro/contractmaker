# Revisión adversarial · e1-h4-choose-deliverables · E1-H4.T4

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 2 Minor, 1 Question)

Revisión del ticket E1-H4.T4 (grupo 4 de `tasks.md`). El usuario decidió el 20/12/2026
corregir AR-1 y AR-2 y aceptar AR-3.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | Ningún test añade otro entregable después de pintar varias filas de golpe | Corregido en `329f70a` |
| AR-2 | Minor | Confirmado | Ningún test fija que el aviso quede por encima de los campos | Corregido en `7e8ceef` |
| AR-3 | Question | Confirmado | Si falla el guardado y se vuelve a pulsar «Añadir entregable», quedan dos | Aceptado |

**Clasificación:** «Confirmado», la evidencia es real y el escenario de fallo es plausible.
No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h4-choose-deliverables`; cambio `openspec/changes/e1-h4-choose-deliverables`;
  ticket E1-H4.T4 de `docs/backlog/E1-crear-encargo/E1-H4-elegir-los-entregables.md`.
- Rango revisado: `2db4818..df08bc5`. Solo el grupo 4 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `df08bc5` | Verde: Ruff sin avisos, 432 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| 8 mutantes en un worktree temporal: 7 con `tests/ui` y 1 con `tests/ui/test_job_page.py` | 5 muertos y 3 supervivientes (AR-1, AR-2) |
| Búsqueda de emails e IBAN en el diff | Ninguno |
| `git worktree list` al terminar | El worktree temporal está borrado |
| Tras corregir: un mutante equivalente al de AR-1 y el de `z-10`, con `tests/ui/test_job_page.py` | Los dos mueren (1 test cada uno) |
| Tras corregir: las comprobaciones de `./tests.sh`, con los tests repartidos en contenedores | 432 tests en verde, Ruff, prueba de humo y comprobación de la imagen |

## Hallazgos

### AR-1 · Añadir después de pintar varias filas (Minor, confirmado)

`DeliverableList` cuenta las filas ya pintadas para añadir solo las nuevas. El código es
correcto, pero un mutante que dejaba corta esa cuenta al pintar varias filas de golpe
sobrevivía: al abrir un encargo con 3 entregables y añadir otro, la página repetiría filas.
El test de las dos pestañas añade ahora uno más en la segunda, que acaba de pintar dos, y
comprueba la lista entera. E1-H4.T5 reescribe esa comparación para quitar filas.

### AR-2 · El aviso, por encima de los campos (Minor, confirmado)

Sin la clase `z-10` de `JobSaver`, los campos se pintarían sobre el aviso al pasar por debajo
de él, y la spec pide que siga a la vista. Solo lo cubría la comprobación a mano de la tarea
4.5; el test del aviso comprueba ahora también esa clase. Se acepta sin test que, con el
aviso oculto, `JobSaver` se oculte entero: solo evita un hueco vacío en la página.

### AR-3 · Repetir la pulsación después de un fallo (Question, confirmado)

Si no se puede guardar un entregable añadido, sigue en el encargo y en la lista, como pide la
spec. Si el diseñador arregla el directorio y vuelve a pulsar «Añadir entregable», se guardan
el pendiente y otro nuevo. Para reintentar sin añadir tiene que salir de un campo de datos, y
el aviso no lo dice. Se acepta tal cual: el fallo es poco frecuente, el duplicado se ve en la
lista y, con E1-H4.T5, se puede quitar.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `_shown += 1` en vez de `len(deliverables)` | `deliverable_list.py` | Sí | Muerto (4 tests) |
| Quitar `self._saver.save()` de `add` | `deliverable_list.py` | Sí | Muerto (7 tests) |
| `deliverables[-1:]` en vez de `[self._shown:]` | `deliverable_list.py` | Sí | Muerto (3 tests) |
| `_shown` corto tras pintar varias filas de golpe | `deliverable_list.py` | Sí | Superviviente (AR-1); muerto tras la corrección |
| No ocultar el aviso tras un guardado correcto | `job_saver.py` | Sí | Muerto (5 tests) |
| `retry()` guarda siempre | `job_saver.py` | Sí | Muerto (4 tests) |
| Quitar `z-10` | `job_saver.py` | Sí | Superviviente (AR-2); muerto tras la corrección |
| Quitar `self.set_visibility(visible)` | `job_saver.py` | Sí | Superviviente, aceptado (AR-2) |
| Quitar `self._button.disable()` | `deliverable_picker.py` | No | Muerto, razonado |
| No mostrar la descripción elegida | `deliverable_picker.py` | No | Muerto, razonado |
| Guardar antes de pintar la fila nueva | `deliverable_list.py` | No | Equivalente, razonado |

## Lo que resistió

- Cada scenario del ticket tiene un test que comprueba su `THEN`, casi siempre leyendo la
  base de datos.
- Guardar, reintentar y registrar el fallo hacen en `JobSaver` lo mismo que hacían en
  `JobDataForm`.
- Dos tipos con el mismo nombre corto se confundirían en `DeliverablePicker`, pero la carga
  de la configuración los rechaza.
- Las pestañas comparten el encargo: la que añade la última pinta también lo de la otra, en
  orden.
- Con «PDF generado», el dominio rechaza añadir; que la página lo explique queda para E3.
- Las capas, las anotaciones, los idiomas, las citas de los tests y los estados declarados.
- El diff no toca el dominio ni la persistencia, y no tiene firmas, emails ni IBAN.
- Sin comprobar por el revisor: lo que solo se ve en un navegador (el aviso al desplazar, el
  teclado y 1366 × 768), que está en las notas de la tarea 4.5.
