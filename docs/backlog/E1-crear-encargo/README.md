# E1 · Crear un encargo y elegir lo que incluye

**Resultado:** el diseñador da de alta el encargo y elige qué se entrega y qué
documentación debe aportar el cliente.
**Jobs:** JTBD-1, JTBD-2, JTBD-4
**Depende de:** I0
**Terminada cuando:** el diseñador crea un encargo con cliente, proyecto y fecha de
comienzo, y recibe su número de contrato; le añade dos entregables del catálogo con una
nota cada uno y elige la documentación; al cerrar y volver a abrir la herramienta, el
encargo sigue en la lista con esos datos. (recorrido: creo un encargo con el cliente y el
proyecto; elijo los entregables, con su nota, y la documentación que debe aportar el
cliente)

| Origen | Elementos |
|---|---|
| Alcance | Crear un encargo (Must); Elegir los entregables con una nota libre en cada uno (Must); Elegir la documentación que debe aportar el cliente (Must); Ver la lista de encargos (Must); Catálogos fijos (Must) |
| RF | RF-1, RF-2, RF-4, RF-5, RF-6, RF-7 (en parte: abrir un encargo y editar los datos que se introducen en E1, siempre en preparación), RF-9, RF-10, RF-11, RF-12, RF-32, RF-43 |
| RNF | RNF-6, RNF-7 |

## Pendiente de I0

- Si guardar un encargo falla (disco lleno, directorio de datos sin escritura), la
  pantalla no dice nada y el error solo queda en el registro
  (`contractmaker/ui/new_job_form.py`). Al rehacer la pantalla, mostrar en castellano que
  el cambio no se ha guardado (RNF-7, RNF-10). Viene de AR-5 de la revisión adversarial de
  I0-T2.

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E1-1 · Crear un encargo](E1-1-crear-un-encargo.md) | — |
| 2 | [E1-2 · Ver la lista de encargos](E1-2-ver-la-lista-de-encargos.md) | E1-1 |
| 3 | [E1-3 · Completar los datos del encargo](E1-3-completar-los-datos-del-encargo.md) | E1-2 |
| 4 | [E1-4 · Elegir los entregables](E1-4-elegir-los-entregables.md) | E1-3 |
| 5 | [E1-5 · Elegir la documentación del cliente](E1-5-elegir-la-documentacion-del-cliente.md) | E1-3 |
