# Revisión adversarial de E4-H3.T3

- **Fecha:** 26/12/2026.
- **Veredicto:** PASS WITH GAPS. El único Major (AR-1) está corregido, y también el Minor (AR-2).
- **Rango revisado:** `ee6a116..fc3fe2e`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `fc3fe2e` | En verde: 1475 tests, cobertura del 99 %, lint, formato, prueba de humo y comprobaciones de la imagen |
| `./tests.sh` con el mutante A, suite completa | En verde: sobrevive |
| `./tests.sh` con los mutantes B y C a la vez, suite completa | En verde: sobreviven los dos |
| `./tests.sh tests/ui/test_job_deadlines.py` con D, E y F, por separado | Los 3 muertos |
| `./tests.sh tests/ui/test_job_page.py -k with_a_pdf` con G | Muerto |
| `./tests.sh` con la corrección de AR-1 | En verde: 1477 tests |

El revisor no ejecutó `./tests-browser.sh` ni repitió la comprobación a mano; sus resultados están en las notas
de la tarea 3.5.

## Hallazgos

### AR-1 (Major, confirmado): ningún test comprobaba dos reintentos de un guardado fallido

Salir del plazo acordado con un valor no válido, o con los mismos días escritos de otra forma (`03` con 3
acordado), reintenta un guardado que había fallado, pero solo se probaba salir sin cambiarlo. Sin esos
reintentos la suite seguía en verde, y un cambio pendiente podía perderse al cerrar la herramienta, con el
aviso de que no se había guardado en pantalla. El código entregado era correcto.

**Corregido** (`fc5c9e2`):
`test_a_change_not_saved_is_tried_again_on_leaving_an_agreed_turnaround_that_takes_nothing` sale del campo con
`0` y con `03`. Cada mutante hace fallar su caso.

### AR-2 (Minor, confirmado): los artefactos no recogían el solo lectura adelantado

`design.md` seguía diciendo que hasta E4-H3.T4 se podía escribir el plazo de un encargo con «PDF generado», y la
tarea 4.2 seguía pidiendo el solo lectura ya hecho. Quien la marcara por verlo hecho podía dejar sin escribir
los tests de CA-14 y CA-15.

**Corregido** (`375a598`): quitado el riesgo de `design.md`, y la tarea 4.2 pide solo los tests.

## Mutantes

Todos en `contractmaker/ui/agreed_turnaround.py`, salvo donde se indica.

| Mutante | Ejecutado | Estado |
|---|---|---|
| A. Sin `retry()` con un valor no válido | sí | Superviviente; muerto tras AR-1 |
| B. Sin `retry()` con los mismos días escritos de otra forma | sí | Superviviente; muerto tras AR-1 |
| C. Sin `unless_locked()` | sí | Superviviente. Lo prueba CA-15, de la tarea 4.2 |
| D. Sin comprobar que el encargo sigue siendo urgente | sí | Muerto |
| E. `refresh()` pisa lo escrito sin tomar | sí | Muerto |
| F. Sin `retry()` al salir sin cambios | sí | Muerto |
| G. Campo editable con «PDF generado» | sí | Muerto |
| No apuntar el campo en `saver.fields` | no, razonado | Muerto |
| No quitar el error al corregir | no, razonado | Muerto |
| `parse_days`: sin recortar los dígitos | no, razonado | Muerto |
| `parse_days`: `\d` en vez de `[0-9]` | no, razonado | Muerto |
| Límites 1 y 9999 de `validate_agreed_days` | no, razonado | Muertos |

Al revisar E4-H3.T4 hay que repetir el mutante C.

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de T3 (CA-1 a CA-8, CA-11 y CA-12) tiene un test que comprueba su `THEN`.
- El campo nunca se rellena con el plazo calculado, y entrar y salir sin escribir no acuerda nada.
- El diff no toca importes ni redondeos, y el total de 672,28 € se comprueba con el plazo acordado.
- Una ventana atrasada que no toca el campo no deshace el plazo de otra, y si el encargo se desmarcó en otra,
  lo escrito no llega.
- El dominio rechaza el cambio en un encargo bloqueado, y el campo sale en solo lectura.
- Los errores están en castellano, con el singular y el plural bien en la página y en el contrato.
- `parse_days` aguanta vacío, espacios, ceros delante, signos, decimales, dígitos de otras escrituras y textos muy
  largos.
- El dominio no depende de la interfaz, y en el diff no hay firmas, IBAN ni emails.
- Un encargo desmarcado no usa el plazo acordado, probado en pantalla con 5 y 10 días.
