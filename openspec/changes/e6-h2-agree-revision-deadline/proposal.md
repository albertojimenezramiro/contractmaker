## Why

El plazo de cambios sale hoy siempre de la fórmula (el doble del de realización), pero a veces se negocia
otro con el cliente, y el contrato no puede llevarlo. Es la historia E6-H2 (RF-20), la última de la épica E6.

## What Changes

- Un encargo no urgente admite un **plazo de cambios acordado**, de 1 a 9999 días laborables, que sustituye al
  calculado aunque cambien las horas, hasta que se borra.
- Si el encargo pasa a urgente, el plazo de cambios es 0 y el acordado se conserva; vuelve al desmarcarlo.
- El plazo acordado se guarda con el encargo (migración 9).
- La página de un encargo no urgente tiene un campo «Plazo de cambios acordado (días laborables)»: vacío, el
  calculado.
- El contrato lleva el plazo que cuenta. No se genera si el acordado es menor que el de realización, ni con un
  valor no válido en el campo (RF-22).
- Con «PDF generado», el campo es de solo lectura.
- Un test recorre la épica E6 entera.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `calculations`: el plazo de cambios admite el acordado en un encargo no urgente.
- `estimates`: el campo del plazo de cambios acordado en la página; el plazo de cambios de un encargo no urgente
  ya no es solo de lectura.
- `jobs`: conservar el plazo acordado, el aviso si no se guarda, dos ventanas y «PDF generado».
- `job-storage`: la columna nueva, la migración 9 y la durabilidad del plazo acordado.
- `contracts`: el plazo acordado en el PDF, y lo que impide generarlo.

## Impact

- Código: `contractmaker/domain/` (`job.py`, `contract.py`), `contractmaker/persistence/`, `contractmaker/ui/`
  (el campo del plazo acordado pasa a servir para los dos plazos, `job_deadlines.py`,
  `contract_generation.py`) y `dev/component_catalog.py`. La plantilla del contrato no cambia: ya escribe el
  plazo que le da el encargo.
- Datos: esquema en la versión 9, con copia previa. La versión anterior de la herramienta no lo abre.
- Documentación: glosario («Plazo de cambios») y guía de interfaz (el componente del plazo acordado).
- Sin dependencias nuevas.
