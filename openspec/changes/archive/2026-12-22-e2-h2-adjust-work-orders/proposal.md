# Proposal

## Why

Desde E2-H1, un entregable trae las órdenes habituales de su tipo y de sus horas sale su
importe, pero el diseñador no puede quitar las que sobran ni añadir otras: el trabajo que
no encaja en esas órdenes, como la maqueta, se queda sin precio. La historia E2-H2
(`docs/backlog/E2-estimar-precio-y-plazo/E2-H2-ajustar-las-ordenes-de-un-entregable.md`)
pide añadir a un entregable cualquier orden del catálogo, de cualquier categoría, y
quitar las que no se necesitan (RF-14, RF-42). Para eso el catálogo de ejemplo tiene que
traer las 29 órdenes de la plantilla, y no solo las 12 de la categoría 140 (RF-32).

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E2-H2.T1 · Añadir y quitar órdenes de un entregable.** A un entregable se le añade
  cualquier orden del catálogo, sin horas y en su sitio según el orden del catálogo. Entra
  con la descripción y la tarifa fijadas en el encargo, si otro entregable ya la tiene, o
  con las del catálogo (RF-39); como al añadir un entregable, su lugar se pone al día en
  todos los entregables que la tienen. Una orden que el entregable ya tiene no se añade
  otra vez. Se quita una orden con sus horas, y el entregable puede quedarse sin ninguna.
- **E2-H2.T2 · Las 29 órdenes de la plantilla en el catálogo.** El `catalogos.toml` de
  ejemplo pasa de la categoría 140 con 12 órdenes a las 7 categorías y 29 órdenes de la
  plantilla de presupuesto, con sus códigos, descripciones y tarifas. Los tipos de
  entregable siguen trayendo de la 140-100 a la 140-111.
- **E2-H2.T3 · Añadir una orden en la página.** Debajo de las órdenes de cada entregable,
  un desplegable con las órdenes del catálogo agrupadas en sus categorías, cada una con
  su código, descripción y tarifa, y el botón «Añadir orden». Las categorías no se pueden
  elegir, y las órdenes que el entregable ya tiene tampoco. La orden añadida aparece en
  su sitio sin repintar las demás filas.
- **E2-H2.T4 · Quitar una orden en la página.** Cada orden tiene su botón «Quitar», que la
  quita al momento, sin confirmación, y guarda. Un entregable sin órdenes lo dice y sigue
  admitiendo órdenes nuevas.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `estimates`: añadir y quitar órdenes de un entregable, con las reglas de la tarifa
  fijada al volver a añadir una orden (RF-14, RF-42, RF-39).
- `configuration`: el catálogo de ejemplo trae las 7 categorías y las 29 órdenes de la
  plantilla (RF-32).
- `job-storage`: las órdenes añadidas y quitadas se conservan tras un cierre forzado, y
  dos pestañas que añaden, quitan o escriben horas en la misma orden no se estorban.

## Impact

- **Código modificado:** `contractmaker/domain/job.py` (`Job.add_work_order`,
  `Job.remove_work_order` y `DuplicateWorkOrderError`); `contractmaker/ui/estimate.py`,
  con el componente nuevo `WorkOrderPicker`, el botón «Quitar» de cada fila y
  `DeliverableEstimate` sin repintar las filas que ya tiene; `contractmaker/ui/deliverable_list.py`
  y `contractmaker/ui/job_page.py`, que pasan las categorías del catálogo; y
  `dev/component_catalog.py`.
- **Configuración:** `config-sample/catalogos.toml`, con 17 órdenes y 6 categorías más.
  Cambia la posición de la 140-100 a la 140-111 en el catálogo de ejemplo (de 1–12 a
  11–22), así que hay que ajustar los tests que la comprueban.
- **Datos:** ninguno. Las tablas de E2-H1 ya guardan cualquier orden en cualquier
  entregable; no hay migración.
- **Documentación:** `docs/interfaz.md`, con `WorkOrderPicker` y el patrón de añadir una
  orden; y el README de E2, si alguna nota queda resuelta.
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** las horas totales, el subtotal, el IVA, el total y los pagos
  (E2-H3); los plazos (E2-H4); cambiar la tarifa de una orden en un encargo (RF-16, E6); y
  la página en solo lectura con «PDF generado» (E3, E5). El total de horas que cita la
  aceptación de RF-42 llega con E2-H3.
