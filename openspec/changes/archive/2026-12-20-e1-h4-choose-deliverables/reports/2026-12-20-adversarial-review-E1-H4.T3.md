# Revisión adversarial · e1-h4-choose-deliverables · E1-H4.T3

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del ticket E1-H4.T3 (grupo 3 de `tasks.md`). El usuario decidió corregir el
hallazgo el 20/12/2026.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | Las reglas de las órdenes habituales solo se prueban en el primer tipo de entregable | Corregido en `ada3afd` |

**Clasificación:** «Confirmado», la evidencia es real y el escenario de fallo es plausible.
No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h4-choose-deliverables`; cambio `openspec/changes/e1-h4-choose-deliverables`;
  ticket E1-H4.T3 de `docs/backlog/E1-crear-encargo/E1-H4-elegir-los-entregables.md`.
- Rango revisado: `7ddbb90..fc8896e`. Solo el grupo 3 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `fc8896e` | Verde: Ruff sin avisos, 416 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| Script del revisor que compara `tipos de entregables.odt` con `config-sample/catalogos.toml` | 8 frente a 8, en el mismo orden; 7 descripciones idénticas y, en la nocturna interior, solo «*JPG» por «*.JPG» |
| 5 mutantes en un worktree temporal, con `tests/integration/test_configuration.py` | 4 muertos y 1 superviviente (AR-1) |
| Búsqueda de emails e IBAN en el diff | Ninguno |
| `git worktree list` al terminar | El worktree temporal está borrado |
| Tras corregir AR-1: el mutante superviviente, otra vez, y `./tests.sh` | El mutante muere (1 test); 416 tests en verde |

## Hallazgos

### AR-1 · Las órdenes habituales solo se prueban en el primer tipo (Minor, confirmado)

El código valida todos los tipos, pero los casos de error de `test_configuration.py` editaban
siempre el primero del fichero. Si una regresión dejara de validar a partir del segundo, un
catálogo con la `"140-199"` en el quinto tipo arrancaría sin aviso, en contra del scenario
«Orden habitual que no existe». El hueco es anterior al ticket: con un solo tipo en el
ejemplo no se podía probar editando ese fichero. El caso de la orden que no existe edita
ahora el último tipo y comprueba que el mensaje lo nombra. Los demás casos siguen editando el
primero.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Volver a la errata «*JPG» en la nocturna interior | `catalogos.toml` | Sí | Muerto |
| Quitar la 140-106 de las órdenes habituales del último tipo | `catalogos.toml` | Sí | Muerto |
| «2106 px» por «2160 px» en el último tipo | `catalogos.toml` | Sí | Muerto |
| Nombre corto «exterior con iluminación artificial nocturna» | `catalogos.toml` | Sí | Muerto (2 tests) |
| Comprobar las órdenes inexistentes solo en el primer tipo | `loader.py`, fuera del diff | Sí | Superviviente (AR-1); muerto tras la corrección |
| Intercambiar dos tipos, o quitar o añadir uno | `catalogos.toml` | No | Muerto, razonado |

## Lo que resistió

- Los dos scenarios de `configuration` que cambian tienen tests que comprueban su `THEN`:
  nombres, orden, descripciones enteras y órdenes habituales de los 8 tipos.
- El test sustituido no pierde comprobaciones, y el caso del tipo repetido sigue provocando
  una repetición real.
- Las claves son las que ya se validaban, y el respaldo por bloques no cambia.
- El diff no toca importes, guardado, bloqueo, fechas ni el `Host`, y no tiene firmas,
  emails ni IBAN.
- Sin comprobar por el revisor: la integración continua tras el push (P-1) y el recorrido a
  mano del final de la historia (N-FUN-2).
