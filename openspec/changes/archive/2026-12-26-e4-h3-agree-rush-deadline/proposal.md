## Why

El plazo de realización de un encargo urgente sale hoy de sus horas, como el de cualquier otro, cuando en
realidad se acuerda con el cliente y depende de cuántas horas al día puede dedicarle el diseñador. Es la
historia E4-H3 (RF-38), la última de la épica E4.

## What Changes

- Un encargo urgente admite un **plazo acordado**, de 1 a 9999 días laborables, que sustituye al calculado
  aunque cambien las horas, hasta que se borra.
- Si el encargo deja de ser urgente, usa el calculado y conserva el acordado, que vuelve al marcarlo.
- El plazo acordado se guarda con el encargo (migración 8).
- La página de un encargo urgente tiene un campo «Plazo acordado (días laborables)»: vacío, el calculado.
- El contrato lleva el plazo que cuenta. Un valor no válido en el campo impide generarlo mientras el encargo
  es urgente.
- Con «PDF generado», el campo es de solo lectura.
- Un test recorre la épica E4 entera.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `calculations`: el plazo de realización admite el acordado en un encargo urgente.
- `estimates`: el campo del plazo acordado en la página; el plazo de realización de un urgente ya no es solo
  de lectura.
- `jobs`: conservar el plazo acordado, el aviso si no se guarda, dos ventanas y «PDF generado».
- `job-storage`: la columna nueva, la migración 8 y la durabilidad del plazo acordado.
- `contracts`: el plazo acordado en el PDF y el valor no válido que impide generarlo.

## Impact

- Código: `contractmaker/domain/` (`job.py`, `formats.py`), `contractmaker/persistence/`, `contractmaker/ui/`
  (`base.py`, un componente nuevo, `job_deadlines.py`, `job_page.py`) y `dev/component_catalog.py`. La
  plantilla del contrato no cambia: ya escribe el plazo que le da el encargo.
- Datos: esquema en la versión 8, con copia previa. La versión anterior de la herramienta no lo abre.
- Documentación: glosario («Plazo de realización») y guía de interfaz (`DaysField`, el patrón del valor a
  mano y los componentes nuevos).
- Sin dependencias nuevas.
- El último ticket necesita E4-H2.T1 en `main` para el recorrido de la épica.
