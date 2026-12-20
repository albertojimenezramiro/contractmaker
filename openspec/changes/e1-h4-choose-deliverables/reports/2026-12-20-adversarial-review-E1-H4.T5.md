# Revisión adversarial · e1-h4-choose-deliverables · E1-H4.T5

**Fecha:** 20/12/2026 · **Veredicto:** PASS WITH GAPS (0 Blocker, 1 Major, 2 Minor). El
Major está corregido.

Revisión del ticket E1-H4.T5 (grupo 5 de `tasks.md`). El usuario decidió el 20/12/2026
corregir AR-1 y AR-3 y dejar AR-2 aceptado.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Major | Confirmado | Un doble clic en «Quitar» quita también el entregable siguiente | Corregido en `67de7cf` |
| AR-2 | Minor | Confirmado | Al salir el aviso de «no guardado», se puede perder un clic en «Quitar» | Aceptado |
| AR-3 | Minor | Confirmado | Quitar en una pestaña lo que otra no pudo guardar parece un éxito | Corregido en `27b2410` (diseño) y `4ea6e7d` |

**Clasificación:** «Confirmado», la evidencia es real y el escenario de fallo es plausible.
Los tres se reprodujeron en Chrome antes de decidir. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h4-choose-deliverables`; cambio `openspec/changes/e1-h4-choose-deliverables`;
  ticket E1-H4.T5 de `docs/backlog/E1-crear-encargo/E1-H4-elegir-los-entregables.md`.
- Rango revisado: `1088e1c..012dfe9`. Solo el grupo 5 de `tasks.md`. Las correcciones son
  posteriores y no han pasado otra revisión adversarial.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `012dfe9` | Verde: Ruff, 447 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| 10 mutantes en un worktree temporal, con `tests/ui` | 8 muertos, 1 equivalente y 1 superviviente cosmético |
| Imagen de producción y Chrome sin interfaz gráfica a 1366 × 768 | AR-1, en 3 de 3; AR-2, con clic de 80 y 150 ms, y no con clic instantáneo |
| Búsqueda de emails e IBAN en el diff | Ninguno |
| `git worktree list` al terminar | El worktree temporal está borrado |
| Tras corregir: las comprobaciones de `./tests.sh`, con los tests repartidos en contenedores | 448 tests en verde, Ruff, prueba de humo y comprobación de la imagen |
| Tras corregir, en Chrome | Dos y tres clics seguidos quitan solo uno; Intro, Espacio y dos clics separados siguen quitando; la segunda pestaña avisa; la nota de otro se conserva 16 de 16 veces |

## Hallazgos

### AR-1 · El doble clic en «Quitar» (Major, confirmado)

Al quitar una fila, la de abajo sube y su «Quitar» queda bajo el cursor. Con seis
entregables, un doble clic en el segundo, con 60, 120 o 200 ms entre clics, quitaba también
el tercero, con su nota y sin aviso. Ahora el navegador no envía el segundo clic de un doble
clic (`event.detail`). A cambio, para quitar varios seguidos sin mover el ratón hay que hacer
una pausa entre clics. El test fija el filtro del botón; lo que hace solo se ve en un
navegador, y se comprobó a mano.

### AR-2 · El aviso mueve la página (Minor, confirmado)

El guardado se dispara al apretar el botón del ratón, al salir de la nota. Si falla, el aviso
empuja la página antes de soltarlo y el clic no llega a «Quitar». Según el revisor, pasa
también cuando el aviso se va; eso no se repitió. Se acepta: es poco frecuente, no se pierden
datos y basta con volver a pulsar. Evitarlo obligaría a reservar un hueco fijo o a tapar
contenido.

### AR-3 · Lo que otra pestaña no pudo guardar (Minor, confirmado)

Con el disco sin escritura, la primera pestaña quitaba un entregable y avisaba; al quitarlo o
anotarlo en la segunda, la fila desaparecía sin aviso y en el disco seguía. Ahora el encargo
se guarda también en ese caso, y la segunda avisa si falla. Cambia la decisión 6 de
`design.md`, que decía que no se guardaba nada; las specs no cambian.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| `_remove` no guarda | `deliverable_list.py` | Sí | Muerto (6 tests) |
| Repintar todas las filas | `deliverable_list.py` | Sí | Muerto (2) |
| Sin reintento al quitar uno ya quitado | `deliverable_list.py` | Sí | Muerto (1) |
| Anotar uno ya quitado no borra su fila | `deliverable_list.py` | Sí | Muerto (1) |
| Quitar `maxlength` | `deliverable_list.py` | Sí | Muerto (1) |
| Quitar la comprobación `field.is_deleted` | `job_saver.py` | Sí | Muerto (1); esa rama ya no existe tras AR-3 |
| Sin reintento en la rama `is_deleted` | `job_saver.py` | Sí | Muerto (1); esa rama ya no existe tras AR-3 |
| `known` no se actualiza tras guardar | `job_saver.py` | Sí | Muerto (2) |
| `current` con un `.strip()` de más | `deliverable_list.py` | Sí | Equivalente: el dominio ya quita los espacios |
| No ocultar la columna de filas vacía | `deliverable_list.py` | Sí | Superviviente cosmético, en una línea anterior al ticket: solo deja un hueco |

## Lo que resistió

- Cada scenario del ticket tiene un test que comprueba su `THEN` leyendo la base de datos.
- La nota recién escrita se conserva al quitar otro entregable, llegue antes el clic o el
  `blur`.
- Con dos entregables iguales, se anota y se quita el correcto.
- Cliente y proyecto se comportan igual que antes de compartir el campo.
- El dominio rechaza anotar y quitar con «PDF generado»; la página en solo lectura es de E3.
- Las capas, las anotaciones, los idiomas, las citas de los tests y los estados declarados.
- El diff no tiene firmas, emails ni IBAN.
- Sin repetir por el revisor: teclear el carácter 141, que está en las notas de la tarea 5.6.
