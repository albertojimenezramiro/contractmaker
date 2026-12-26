# Revisión adversarial de E6-H2.T2

Veredicto: **PASS** (26/12/2026).

## Rango y evidencia

`296af0e..9b74d55` (`f5877b1`, `a2eb2de`, `37d3654`, `9b74d55`).

- `./tests.sh` sobre `9b74d55`: 1657 tests en verde, cobertura del 99 % (`persistence/`, 100 %), con la prueba de humo
  y las comprobaciones de la imagen.
- Los tests de persistencia en un worktree temporal, una vez por cada mutante ejecutado.
- Tras corregir AR-1 y el mutante superviviente (`0c7db44`, `7ba8d9f`), `./tests.sh`: 1658 en verde.

## Hallazgos

### AR-1 · Minor · Confirmado: el README describe mal cuándo existen los plazos acordados

El modelo de datos del `README.md` decía de `agreed_turnaround_days` y `agreed_revision_days` «solo si es urgente» y
«solo si no es urgente», pero los dos se guardan siempre: la urgencia solo decide cuándo se pueden poner y cuándo
cuentan. Quien lo tomara como restricción del dato podría borrar el plazo al cambiar la urgencia.

Decisión del usuario (26/12/2026): corregido en `0c7db44`.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Al guardar de nuevo, no se actualiza el plazo de cambios acordado | Sí | Muerto |
| Un encargo urgente guarda el plazo de cambios vacío | Sí | Muerto |
| La migración 9 sin su `CHECK` | Sí | Muerto |
| El `CHECK` de la migración 9 admite todo menos 0 | Sí | Sobrevivió; corregido en `7ba8d9f`, que prueba también -1 |
| La copia en memoria pierde el plazo | Sí | Muerto |
| La lectura de SQLite devuelve siempre vacío | No, razonado | Muerto |
| Los dos plazos acordados, cruzados al leer | No, razonado | Muerto |
| El `CHECK` de la migración 9 exige 2 días | No, razonado | Muerto |

El superviviente no se contó como hallazgo porque el dominio ya rechaza los negativos. El usuario aprobó cerrarlo
(26/12/2026).

## Lo que resistió

- Los scenarios nuevos de `job-storage` tienen un test que comprueba su `THEN`.
- La migración es nueva, sin editar ninguna publicada, y su test desde la versión 8 comprueba la copia previa.
- El plazo se guarda en la misma transacción que el encargo, y su test mata el proceso con `SIGKILL`.
- Los tests de `add`, `save`, `get` y `list_jobs` corren con SQLite y en memoria.
- Reglas del proyecto y privacidad.
