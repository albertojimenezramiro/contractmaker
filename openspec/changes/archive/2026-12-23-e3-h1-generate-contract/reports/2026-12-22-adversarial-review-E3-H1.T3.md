# Revisión adversarial de E3-H1.T3

- **Fecha:** 22/12/2026.
- **Veredicto:** PASS. Los dos hallazgos, ambos Minor, están corregidos.
- **Rango revisado:** `af8ee0e..7e3863c`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 962 tests, cobertura del 99 %, Ruff, formato, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 16 tests |
| pytest de `tests/domain` y `tests/integration`, en un worktree temporal | 648 tests sin mutar; 6 mutantes, los 6 muertos |

## Hallazgos

### AR-1 (Minor, confirmado): ningún test comprobaba que el último PDF sobreviviera a un cierre forzado

El ticket lo promete en su entrega, y la tarea que lo probaba con el fichero es la 4.2 (RNF-7).

**Corregido** en `7991e8c`, con un test que mata el proceso con `SIGKILL` después de guardar. El
scenario completo, con el fichero PDF, sigue en 4.2.

### AR-2 (Minor, dudoso): nada obligaba a que la fecha y el nombre fueran juntos

La herramienta siempre escribe los dos, pero el esquema admitía uno sin el otro y al leer solo se
miraba la fecha (RF-5).

**Corregido** en `ae49bd2`, con un `CHECK` en la migración 6, que todavía no se había publicado. Sus
tests fallan sin él.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| El guardado no actualiza el nombre del fichero | sí | Muerto |
| El guardado no actualiza la fecha | sí | Muerto |
| El PDF solo se lee si el encargo está bloqueado | sí | Muerto |
| La fecha no se puede volver a vaciar | sí | Muerto |
| El repositorio en memoria solo copia el PDF si está bloqueado | sí | Muerto |
| Quitar el rechazo de «PDF generado» sin PDF | sí | Muerto |
| Rechazar un encargo en preparación que conserva su PDF | no, razonado | Muerto |
| Añadir las columnas en una migración ya existente | no, razonado | Muerto |
| Guardar la fecha en otro formato | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- La migración es nueva y numerada, va en una transacción y, desde la versión 5, conserva los datos,
  deja la copia y mantiene las claves foráneas.
- La fecha, el nombre y el estado se guardan en la misma sentencia y transacción.
- El rechazo del constructor no deja ningún encargo guardado sin leer: la herramienta nunca había
  marcado ninguno como generado.
- Los dos repositorios pasan los mismos tests nuevos.
- El dominio no importa la persistencia, y el diff no lleva ningún email, IBAN ni firma.
