# Proposal

## Why

Un encargo ya tiene sus entregables, pero todavía no tienen precio. La historia E2-H1
(`docs/backlog/E2-estimar-precio-y-plazo/E2-H1-estimar-las-ordenes-habituales-de-un-entregable.md`)
pide que cada entregable nuevo traiga las órdenes habituales de su tipo y que de las horas
del diseñador salga su importe, sin copiar filas ni fórmulas (RF-41, RF-14, RF-15, RF-17,
RF-21, RF-35). Es la base de lo que hace el resto de E2: ajustar las órdenes, el precio y
los plazos del encargo.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E2-H1.T1 · Las órdenes de un entregable y sus importes.** Un entregable nuevo trae sin
  horas las órdenes habituales de su tipo, en el orden del catálogo. Cada orden entra en el
  encargo con la descripción y la tarifa del catálogo de ese momento, y las conserva
  mientras algún entregable del encargo la tenga (RF-39). Las horas de cada orden se
  cambian a través del encargo y se validan, también que su importe se pueda calcular. Cada orden tiene su importe redondeado al
  céntimo, y el importe del entregable es la suma de esos importes. Además, `format_amount`
  deja de aceptar importes no finitos con un error que no es el suyo, y escribe el -0 como
  «0,00 €».
- **E2-H1.T2 · Guardar las órdenes y sus horas.** Las órdenes fijadas en el encargo y las
  horas de cada entregable se guardan con el encargo, en la misma transacción. SQLite pasa
  a comprobar las claves foráneas. La base de datos se migra a la versión 5, y los
  entregables que ya había se quedan sin órdenes.
- **E2-H1.T3 · Ver las órdenes de cada entregable.** En la página del encargo, cada
  entregable muestra sus órdenes con su código, descripción, horas, tarifa e importe, y su
  propio importe. Los importes solo se leen.
- **E2-H1.T4 · Escribir las horas.** Las horas se escriben en un campo nuevo,
  `HoursField`, con coma y hasta 2 decimales, y con el error debajo del campo si no valen.
  Se guardan al salir del campo y los importes se recalculan sin repintar la fila.
- **E2-H1.T5 · Confirmar antes de quitar un entregable con horas.** Quitar un entregable
  que tiene horas pide confirmación con `ConfirmDialog`. Uno sin horas se sigue quitando
  sin preguntar.

## Capabilities

### New Capabilities

- `estimates`: la estimación de cada entregable por órdenes de trabajo: qué órdenes trae,
  sus horas, el importe de cada orden y del entregable, y cómo se ven y se escriben en la
  página del encargo.

### Modified Capabilities

- `jobs`: quitar un entregable con horas pide confirmación.
- `job-storage`: las órdenes y las horas se guardan con el encargo, sobreviven a un cierre
  forzado y no se cruzan entre entregables; el esquema pasa a la versión 5.
- `calculations`: el importe de un entregable suma los importes ya redondeados de sus
  órdenes, y un importe que no se puede escribir da un error de valor, y uno que no se puede calcular
  exactamente, un error de cantidad.

## Impact

- **Código nuevo:** `contractmaker/ui/estimate.py`, con las órdenes de un entregable, y en
  `contractmaker/ui/base.py`, las piezas base `HoursField` y `ConfirmDialog`.
- **Código modificado:** `contractmaker/domain/catalog.py`, `contractmaker/domain/job.py`,
  `contractmaker/domain/calculation.py` y `contractmaker/domain/formats.py`;
  `contractmaker/configuration/loader.py`, que da a cada tipo de entregable sus órdenes
  habituales completas en lugar de sus códigos; los dos repositorios,
  `contractmaker/persistence/migrations.py`, `contractmaker/ui/deliverable_list.py`,
  `contractmaker/ui/job_page.py` y `dev/component_catalog.py`.
- **Datos:** la migración 5 añade dos tablas. Los encargos que ya existen conservan sus
  entregables, sin órdenes. Una versión anterior de la herramienta no abre la base de datos
  migrada; para volver atrás está la copia previa.
- **Documentación:** `docs/interfaz.md`, con los componentes nuevos y las dos piezas base;
  el modelo de datos del `README.md` (§3); `docs/prd/mediciones-rnf.md`, con la medición de
  RNF-5 y la de RNF-6; y el README de E2, sin las cuatro notas que este cambio resuelve, y
  el de E5, porque las órdenes ya quedan fijadas en el encargo desde E2.
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** añadir y quitar órdenes (E2-H2); el subtotal, el IVA, el total
  y los pagos, también el total de la lista de encargos, que sigue en 0,00 € (E2-H3); los
  plazos (E2-H4); cambiar la tarifa de una orden en un encargo (RF-16, E6); y la página en
  solo lectura con «PDF generado» (E3, E5).
