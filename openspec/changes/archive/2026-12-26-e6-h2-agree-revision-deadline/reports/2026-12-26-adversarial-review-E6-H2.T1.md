# Revisión adversarial de E6-H2.T1

Veredicto: **PASS** (26/12/2026).

## Rango y evidencia

`dcc9c71..7db6c2a` (`c816bfb`, `7db6c2a`).

- `./tests.sh` sobre `7db6c2a`: 1639 tests en verde, cobertura del 99 % (`domain/job.py`, 100 %), con la prueba de
  humo y las comprobaciones de la imagen.
- `./tests.sh tests/domain` en un worktree temporal, una vez por cada mutante ejecutado.

## Hallazgos

### AR-1 · Minor · Confirmado: el README conserva otro nombre para el plazo de cambios acordado

`README.md` llama `manual_revision_days` en el modelo de datos a lo que el código llama `agreed_revision_days`, y
dice que ese nombre es una propuesta que fijarán los cambios de E4 y E6. Ninguna tarea lo actualizaba. Lo mismo pasa,
desde antes de este ticket, con `manual_turnaround_days`. En el glosario, además, `agreed_revision_days` no estaba en
la línea «En código» de «Plazo de cambios».

Decisión del usuario (26/12/2026): los nombres del README se corrigen en E6-H2.T2 (tarea 2.1), y la línea del
glosario, en este ticket.

## Mutantes

Todos en `contractmaker/domain/job.py`, salvo el de los límites.

| Mutante | Ejecutado | Estado |
|---|---|---|
| El acordado se mira antes que la urgencia | Sí | Muerto |
| Sin la comprobación del bloqueo | Sí | Muerto |
| Un urgente deja quitar el acordado | Sí | Muerto |
| Sin la validación del rango | Sí | Muerto |
| El acordado se sube hasta el plazo de realización | Sí | Muerto |
| Marcar urgente borra el acordado | Sí | Muerto |
| El rango se comprueba antes que la urgencia | No, razonado | Muerto |
| La urgencia se comprueba antes que el bloqueo | No, razonado | Muerto |
| Los límites 1 y 9999 quedan fuera (`validate_agreed_days`) | No, razonado | Muerto |
| El contrato usa el plazo calculado (`_quote_summary`) | No, razonado | Sobreviviría hoy: lo cubre el scenario de la tarea 3.3, y hay que comprobar en T3 que lo mata |

## Lo que resistió

- Los scenarios de «Plazo de cambios acordado» tienen un test que comprueba su `THEN`; el orden bloqueo, urgencia y
  rango es el del design, y un fallo no cambia nada.
- Sin `float` ni redondeos nuevos; el total con plazo acordado se comprueba.
- Con «PDF generado» no se pone ni se quita, sea o no urgente.
- Nada en la interfaz puede poner todavía el plazo, así que no guardarlo aún no pierde datos.
- Reglas del proyecto y privacidad.
- Entre T3 y T4 se podría generar un contrato con menos días de cambios que de realización. No llega a `main`, porque
  la historia se fusiona entera.
