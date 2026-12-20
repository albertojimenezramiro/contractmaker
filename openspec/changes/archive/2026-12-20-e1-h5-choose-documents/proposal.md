# Proposal

## Why

Un encargo ya dice qué se entrega, pero no qué tiene que aportar el cliente para empezar.
La historia E1-H5
(`docs/backlog/E1-crear-encargo/E1-H5-elegir-la-documentacion-del-cliente.md`) pide elegir
esa documentación del catálogo (RF-12, RF-32), para que el contrato de E3 pida solo lo que
aplica a cada encargo. Con ella se completa E1.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E1-H5.T1 · El encargo pide documentación.** El encargo admite añadir y quitar tipos de
  documentación, cada uno una sola vez. Cada documento se queda con la descripción y el
  orden que tenía en el catálogo al añadirlo.
- **E1-H5.T2 · Guardar la documentación elegida.** Se guarda con el encargo, todo o nada.
  Una base de datos anterior se actualiza al arrancar, con su copia previa.
- **E1-H5.T3 · Los 6 tipos de documentación en el catálogo.** El catálogo que trae la
  herramienta pasa de 2 a 6 tipos, con los textos de la plantilla. **BREAKING** para un
  catálogo propio que repita la descripción de un tipo de documentación: hoy se acepta y
  desde ahora la herramienta no arranca y dice cuáles son.
- **E1-H5.T4 · Elegir la documentación en la página.** La página del encargo muestra todos
  los tipos con su descripción entera, cada uno con una casilla. Marcarla añade el
  documento y desmarcarla lo quita, y se guarda sin más acciones.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `jobs`: se añaden elegir la documentación requerida, su orden y verla entera; el aviso de
  cambio no guardado la incluye.
- `job-storage`: la documentación se guarda con el encargo en la misma transacción,
  sobrevive a un cierre forzado, no depende del catálogo y no se pisa entre pestañas; el
  esquema pasa a la versión 4.
- `configuration`: el catálogo de ejemplo tiene los 6 tipos de documentación, y una
  descripción de documentación repetida no es válida.

## Impact

- **Código nuevo:** `contractmaker/ui/required_document_list.py`.
- **Código modificado:** `contractmaker/domain/catalog.py`, `contractmaker/domain/job.py`,
  `contractmaker/configuration/loader.py`, los dos repositorios,
  `contractmaker/persistence/migrations.py`, `contractmaker/ui/job_page.py`,
  `dev/component_catalog.py` y `config-sample/catalogos.toml`.
- **Datos:** migración a la versión 4 del esquema, con una tabla nueva. Los encargos que ya
  existen quedan sin documentación. Una versión anterior de la herramienta no abre la base
  de datos migrada; para volver atrás está la copia previa.
- **Documentación:** el glosario y el `README.md` (§3), con los nombres en el código del
  tipo del catálogo y del documento del encargo; `docs/interfaz.md`, con el patrón de
  casillas aprobado por el usuario el 20/12/2026 y el componente nuevo; el README de E3, con
  lo que esta historia le deja pendiente; y `docs/prd/mediciones-rnf.md`.
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** la cláusula de documentación del contrato (RF-26, E3), el aviso
  de que falta documentación al generar el PDF (RF-22, E3) y la página en solo lectura con
  «PDF generado» (E3, E5).
