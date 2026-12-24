# Proposal

## Why

El encargo ya tiene sus datos, su precio y sus plazos, pero la herramienta no da lo que el
diseñador envía al cliente: el contrato. Hoy lo monta a mano, y así salió el 20240024 con
una cláusula de urgencias que no tocaba. La historia E3-H1
(`docs/backlog/E3-generar-contrato-pdf/E3-H1-generar-el-contrato-de-un-encargo.md`) pide
generarlo en PDF desde la página del encargo, con el texto de la plantilla actual, y dejar
el encargo bloqueado tal como salió en ese PDF (RF-22 a RF-26, RF-29, RF-33, RF-34, RF-36 y
RF-40).

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E3-H1.T1 · Lo que el encargo aporta a su contrato.** El encargo dice todo lo que le
  falta para generar el contrato y da sus datos: fecha, validez de 30 días, importes,
  plazos, entregables, documentación y nombre del fichero. Al generarse queda bloqueado con
  la fecha y el nombre de su PDF. El mensaje de `JobLockedError` deja de pedir que se vuelva
  a poner en preparación, que no se puede hacer hasta E5.
- **E3-H1.T2 · El contrato en PDF con el texto de la plantilla.** Un módulo nuevo compone el
  PDF con Jinja2 y WeasyPrint (ADR-0023), con el logotipo y el texto fijo de la plantilla.
  La imagen Docker gana las librerías y las fuentes que necesita.
- **E3-H1.T3 · Guardar la fecha y el nombre del último PDF.** Migración 6 de la base de
  datos, con esos dos datos en cada encargo.
- **E3-H1.T4 · Generar el contrato y dejarlo en el directorio de salida.** Una operación
  nueva comprueba el encargo, escribe el PDF y bloquea el encargo, en el orden de ADR-0023.
  Si falla un paso, el encargo no se bloquea. `start.sh` pasa a la aplicación el directorio
  de salida, que hoy solo monta.
- **E3-H1.T5 · Generar el contrato desde la página.** Botón «Generar contrato», confirmación
  con el nombre del fichero y aviso si no se ha podido guardar. Si otra ventana ha cambiado el
  encargo, no se genera: la página se vuelve a pintar y lo avisa.
- **E3-H1.T6 · Decir por qué no se puede generar.** Un aviso dice a la vez todo lo que falta
  en el encargo y todo dato no válido que haya en pantalla.
- **E3-H1.T7 · El encargo con «PDF generado», en solo lectura.** Su página muestra todos los
  datos y el aviso «PDF generado el dd/mm/aaaa.», sin nada que cambiar. Otra ventana que
  siga abierta no cambia nada y pasa a mostrar lo mismo.

## Capabilities

### New Capabilities

- `contracts`: el contrato en PDF de un encargo: qué dice, cuándo se puede generar, cómo se
  llama el fichero y dónde queda (RF-22 a RF-26, RF-29, RF-33, RF-34, RF-36, RNF-4).

### Modified Capabilities

- `jobs`: la fecha del último PDF pasa a conservarse; el bloqueo con «PDF generado» se ve en
  la página, en solo lectura, y vale para otra ventana abierta (RF-5, RF-7, RF-40).
- `job-storage`: la fecha y el nombre del último PDF se guardan, con una migración (RF-4,
  RNF-7).
- `app-startup`: el script pasa a la aplicación el directorio de salida, y los PDF son del
  usuario del equipo y llevan la fecha de España (RF-23, RF-29).
- `quality-checks`: un test comprueba que solo el módulo del contrato usa las librerías que
  componen el PDF (ADR-0023).

## Impact

- **Código nuevo:** `contractmaker/domain/contract.py`; `contractmaker/contract_pdf/`, con la
  plantilla, su CSS y el logotipo; `contractmaker/contract_folder.py`;
  `contractmaker/ui/page_fields.py` y `contractmaker/ui/contract_generation.py`.
- **Código modificado:** `domain/job.py`, `domain/calculation.py`, `open_jobs.py`, `app.py`,
  `main.py`, los dos repositorios, `persistence/migrations.py`, casi todos los componentes de
  la página del encargo, `ui/base.py`, `ui/theme.py` y `dev/component_catalog.py`.
- **Datos:** migración 6, con dos columnas nuevas en `jobs`. Los encargos guardados no
  cambian.
- **Dependencias:** WeasyPrint 70.0, decidida en ADR-0023, y Jinja2 3.1.6, que ya instala
  NiceGUI y pasa a declararse. En la imagen, Pango, HarfBuzz y las fuentes Liberation: unos
  94 MB más.
- **Arranque y tests:** `Dockerfile`, `.dockerignore`, `start.sh` y las fixtures de
  `tests/ui` y `tests/browser`, que pasan a tener un directorio de salida.
- **Documentación, con la aprobación del usuario:** `docs/interfaz.md`, el README de E3, que
  pierde las notas pendientes que esto resuelve, y `docs/glossary.md` si surge un término.
- **Fuera de este cambio:** la tabla del presupuesto (E3-H2); la firma y no generar sin ella,
  el apartado «Conformidad» en una sola página y la medida de RNF-5 (E3-H3); los encargos
  urgentes (E4); volver a poner en preparación y volver a generar (E5).
