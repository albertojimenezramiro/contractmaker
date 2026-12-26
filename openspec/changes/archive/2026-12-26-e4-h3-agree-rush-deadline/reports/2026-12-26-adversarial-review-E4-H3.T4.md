# Revisión adversarial de E4-H3.T4

- **Fecha:** 26/12/2026.
- **Veredicto:** PASS. El único hallazgo, un Minor de tests (AR-1), está corregido.
- **Rango revisado:** `495c4e4..6b743d6`. Incluye el merge de `main` (`d700e78`), con E4-H2, ya revisado en
  su ticket, y documentación de E6. La revisión se centró en lo propio del ticket; del código de E4-H2 que trae
  el merge (`template.html`, `contract.py`, `job.py`) se leyó el diff, sin ejecutar mutantes.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `6b743d6` | En verde: 1533 tests, cobertura del 99 %, lint, formato, prueba de humo y comprobaciones de la imagen |
| `openspec validate e4-h3-agree-rush-deadline --strict` | Válido |
| 3 tests de sondeo sobre el aviso «Corrige el plazo de realización.» | En verde: desaparece al desmarcar «Urgente», al corregir el valor, y si se desmarcó en otra ventana |
| `./tests.sh tests/ui` con 6 mutantes, por separado | 5 muertos y 1 equivalente |
| `./tests.sh` con la corrección de AR-1 | En verde: 1534 tests |

El revisor no ejecutó `./tests-browser.sh` ni repitió la comprobación a mano; sus resultados están en las notas
de la tarea 4.6.

## Hallazgos

### AR-1 (Minor, confirmado): ningún test comprobaba que el aviso de generar se retira al desmarcar «Urgente»

El test de CA-10 desmarca antes de intentar generar, así que nunca había un aviso en pantalla que debiera
irse. Que se vaya depende de que la página avise al campo del plazo antes que a la generación. Con ese orden
invertido solo fallaban tests genéricos de `JobSaver`, y el aviso podía seguir pidiendo corregir un campo que ya
no se ve. El código entregado era correcto.

**Corregido** (`e471563`): `test_unmarking_the_job_takes_away_the_turnaround_to_correct` escribe `0`, intenta
generar y desmarca. Con el orden invertido falla.

## Mutantes

En `contractmaker/ui/agreed_turnaround.py`, salvo donde se indica.

| Mutante | Ejecutado | Estado |
|---|---|---|
| C. Sin `unless_locked()` al salir del campo (pendiente desde T3) | sí | Muerto, por el test de CA-15 |
| Sin registrar la corrección del campo | sí | Muerto |
| `refresh()` no descarta lo escrito cuando el encargo deja de ser urgente | sí | Muerto |
| La corrección en otro lugar del aviso | sí | Muerto, por el test del orden |
| Registrar el campo en un encargo bloqueado | sí | Equivalente: es de solo lectura y esa página no ofrece generar |
| Avisar a los componentes en orden inverso (`job_saver.py`) | sí | Muerto solo por tests de `JobSaver`; tras AR-1, también por el del aviso |
| La corrección se devuelve aunque el valor sea válido | no, razonado | Muerto |
| Sin comprobar la urgencia al salir del campo | no, razonado | Muerto (ejecutado en T3) |

## Descartados

Ninguno.

## Lo que resistió

- CA-9, CA-10 y CA-13 a CA-15 tienen test, y cada uno comprueba su `THEN`. CA-9 y CA-10 se prueban saliendo y
  sin salir del campo.
- Un campo oculto con un `0` no bloquea la generación ni llega al encargo, y los días acordados vuelven al
  marcar de nuevo.
- Con «PDF generado» el campo sale en solo lectura; una ventana atrasada recibe el rechazo del dominio y en disco
  no cambia nada.
- En dos ventanas, el cambio de proyecto en la atrasada conserva el plazo, y si el encargo se desmarcó en otra, se
  repinta, avisa y genera al segundo intento.
- El aviso nombra la fecha, las horas y el plazo en el orden de la página.
- El recorrido de la épica (N-FUN-3) parte de la pantalla de inicio, cubre el «Terminada cuando» y lee el disco
  con un repositorio nuevo.
- El ticket no toca cálculos, redondeos, persistencia, migraciones ni configuración.
- El merge de `main` no deja la spec de `jobs` ni el glosario en conflicto.
- En el diff no hay emails, IBAN ni imágenes.
