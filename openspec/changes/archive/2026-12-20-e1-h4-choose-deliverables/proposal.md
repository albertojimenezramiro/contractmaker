# Proposal

## Why

Un encargo ya se crea, se abre y se corrige, pero no dice qué se va a entregar. La
historia E1-H4 (`docs/backlog/E1-crear-encargo/E1-H4-elegir-los-entregables.md`) pide
elegir los entregables del catálogo, distinguir con una nota los del mismo tipo y quitar
los que sobren (RF-9, RF-10, RF-11, RF-32). Es lo que E2 estimará y E3 llevará al
contrato.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E1-H4.T1 · El encargo tiene entregables, con su nota.** El encargo admite añadir
  entregables de un tipo del catálogo, anotarlos y quitarlos. Cada uno se queda con los
  textos que tenía el catálogo al añadirlo.
- **E1-H4.T2 · Guardar los entregables.** Se guardan con el encargo, todo o nada. Una base
  de datos anterior se actualiza al arrancar, con su copia previa.
- **E1-H4.T3 · Los 8 tipos de entregable en el catálogo.** El catálogo que trae la
  herramienta pasa de 1 a 8 tipos, con los textos de la plantilla.
- **E1-H4.T4 · Añadir y ver los entregables en la página.** La página del encargo los
  muestra en el orden en que se añadieron. El tipo se elige en un desplegable que enseña
  su descripción completa, y se añade con un botón. El aviso de cambio no guardado pasa a
  ser uno para toda la página y se queda a la vista al desplazarse.
- **E1-H4.T5 · Escribir la nota y quitar un entregable.** La nota se guarda al salir del
  campo y no pasa de 140 caracteres. Quitar un entregable no pide confirmación, porque
  todavía no puede tener horas.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `jobs`: se añaden elegir los entregables, su nota, quitarlos y que el aviso de cambio no
  guardado sea uno para toda la página.
- `job-storage`: los entregables se guardan con el encargo en la misma transacción,
  sobreviven a un cierre forzado y no se pisan entre pestañas; el esquema pasa a la
  versión 3.
- `configuration`: el catálogo de ejemplo tiene los 8 tipos de entregable.
- `calculations`: el importe total también es 0,00 € con entregables, mientras no tengan
  órdenes de trabajo.

## Impact

- **Código nuevo:** `contractmaker/persistence/transaction.py`,
  `contractmaker/ui/job_saver.py`, `contractmaker/ui/deliverable_picker.py` y
  `contractmaker/ui/deliverable_list.py`.
- **Código modificado:** `contractmaker/domain/job.py`, los dos repositorios,
  `contractmaker/persistence/migrations.py`, `contractmaker/app.py`,
  `contractmaker/ui/job_page.py`, `contractmaker/ui/job_data_form.py`,
  `dev/component_catalog.py` y `config-sample/catalogos.toml`.
- **Datos:** migración a la versión 3 del esquema, con una tabla nueva. Los encargos que
  ya existen quedan sin entregables. Una versión anterior de la herramienta no abre la
  base de datos migrada; para volver atrás está la copia previa.
- **Documentación:** `docs/interfaz.md`, con las dos reglas aprobadas por el usuario el
  19/12/2026 (añadir desde el catálogo y un solo aviso por página), los componentes nuevos
  y `ConfirmDialog` aplazado a E2; los README de E2 y E3, con lo que esta historia les
  deja pendiente; y el modelo de datos del `README.md`.
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** las órdenes habituales y las horas (RF-41, RF-14; E2), la
  confirmación al quitar un entregable con horas (E2), la página en solo lectura con «PDF
  generado» (E3, E5), la documentación requerida (E1-H5) y reordenar los entregables
  (RF-9 lo excluye).
