# Proposal

## Why

El número de contrato es un `int` suelto, y su estructura (el año por 10 000 más un
correlativo de 4 cifras que sigue entre años, RF-2) se repite en tres sitios:
`next_contract_number` en `domain/calculation.py`, `% 10_000` en el repositorio en
memoria y `% 10000` en el SQL del repositorio SQLite. El criterio «Clases y funciones» de
`CLAUDE.md` pide un objeto de valor inmutable para un dato con estructura o reglas
propias. Se hace ahora, antes de E2, para que las historias que vienen usen el número
como un concepto del dominio y no como un entero.

Es una refactorización fuera del backlog: no sale de ninguna historia ni cierra ningún
criterio.

## What Changes

- **Objeto de valor `ContractNumber`** en el dominio, con su año y su correlativo. Sabe
  dar el número de un encargo nuevo a partir del último (empieza en 25 sin encargos
  previos y continúa entre años), y convertirse en el entero de 8 cifras y desde él.
- **`Job.contract_number` pasa a ser un `ContractNumber`**, y también lo son los
  parámetros y resultados de `JobRepository` y `OpenJobs` que hoy son el número como
  `int`. El entero queda solo donde el número sale del dominio: la columna de la base de
  datos y las filas de la tabla de la interfaz.
- **`next_contract_number` y `FIRST_SEQUENCE_NUMBER` salen de `calculation.py`**: la
  regla pasa a `ContractNumber`.
- **El repositorio en memoria** ordena por el correlativo del objeto. **El de SQLite**
  sigue ordenando por `contract_number % 10000` en SQL, porque la base de datos guarda el
  entero; no hay migración.
- **Correlativo fuera de 1–9999:** `ContractNumber` lo rechaza con `ValueError`. Hoy el
  siguiente al 20269999 sería el 20270000, un número equivocado y sin aviso. Es el único
  cambio de comportamiento, en un límite al que no se llega en la práctica, y no es una
  regla del producto: no entra en las specs.
- **Convenciones:** `CLAUDE.md` añade el tipo de rama `refactor/`, y el glosario añade
  `ContractNumber` en el «En código» de Encargo (DoD P-6).

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

Ninguna. Los requisitos del número de contrato (`calculations`) y de su guardado
(`job-storage`) no cambian (`skip_specs: true`).

## Impact

- **Dominio:** un módulo nuevo `contractmaker/domain/contract_number.py`; cambian
  `job.py`, `repository.py` y `calculation.py`.
- **Aplicación:** `open_jobs.py`.
- **Persistencia:** `sqlite_repository.py` y `memory_repository.py`. El esquema no cambia.
- **Interfaz:** `ui/job_list.py` (la fila lleva el entero) y `ui/new_job_form.py` (el
  aviso «Encargo 20260025 creado» sigue igual).
- **Catálogo de estados:** `dev/component_catalog.py` construye sus encargos con el nuevo
  tipo.
- **Tests:** las aserciones con el número cambian su valor esperado al nuevo tipo, con el
  mismo número; los tests de `next_contract_number` pasan a los de `ContractNumber`.
  Excepción acordada a N-REF-1, explicada en `design.md`.
- **Documentación:** `CLAUDE.md` (tipo de rama) y `docs/glossary.md` (Encargo).
