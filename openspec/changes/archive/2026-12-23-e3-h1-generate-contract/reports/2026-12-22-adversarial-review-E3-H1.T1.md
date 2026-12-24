# Revisión adversarial de E3-H1.T1

- **Fecha:** 22/12/2026.
- **Veredicto:** PASS WITH GAPS. Los tres hallazgos están corregidos.
- **Rango revisado:** `a5542df..6a31af1`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 916 tests, cobertura del 99 %, Ruff, formato, prueba de humo y comprobaciones de la imagen |
| pytest de `tests/domain` y `test_job_repository.py`, en un worktree temporal | 463 tests sin mutar; 8 mutantes: 6 muertos y 2 supervivientes |
| Toda la suite de pytest con cada superviviente | 916 en verde en los dos casos |
| El encargo de referencia con 1,01 horas en una orden | Total 448,45 €, anticipo 224,23 € y último pago 224,22 € |
| Un cliente largo con las tildes descompuestas (NFD) | El nombre del fichero acaba en una «e» sin su tilde |

## Hallazgos

### AR-1 (Major, confirmado): ningún test distinguía el anticipo del último pago en el contrato

Intercambiarlos en `Job.contract` dejaba la suite en verde, porque en el encargo de referencia los
dos valen 224,09 €.

**Corregido** en `ee332d3`, con un total impar en céntimos. El mutante muere.

### AR-2 (Major, confirmado): ningún test distinguía la descripción completa del nombre corto

El encargo de referencia usa el mismo texto en los dos (RF-25).

**Corregido** en `ee332d3`, con un tipo cuyo nombre corto es distinto de su descripción. El mutante
muere.

### AR-3 (Minor, dudoso): el recorte del nombre podía quitar la tilde a la última letra

Con el cliente en NFD, la tilde es un carácter aparte y el recorte podía dejarla fuera (RF-23).

**Corregido** en `0c8022f`: el nombre del fichero se forma en NFC. El contrato muestra el cliente tal
como se escribió.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Intercambiar `deposit` y `final_payment` | sí | Superviviente (AR-1); muerto tras la corrección |
| `description` → `short_name` en el contrato | sí | Superviviente (AR-2); muerto tras la corrección |
| `any` → `all` en `has_hours` | sí | Muerto |
| Quitar la comprobación del bloqueo en `contract()` | sí | Muerto |
| `<` → `<=` en la fecha de comienzo | sí | Muerto |
| No restaurar el PDF al deshacer | sí | Muerto |
| `errors="ignore"` → `"replace"` en el recorte | sí | Muerto |
| Documentación sin ordenar | sí | Muerto |
| `VALIDITY_DAYS` 30 → 31 | no, razonado | Muerto |
| Límite de 254 o 256 bytes | no, razonado | Muerto |
| Quitar uno de los nueve caracteres | no, razonado | Muerto |
| Quitar la comprobación del bloqueo en `mark_pdf_generated` | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Los obstáculos salen todos a la vez y en el orden de la página, con las filas de CA-13 y los dos
  lados de CA-14.
- El contrato toma los importes ya calculados: no hay `float` ni redondeos nuevos, y anticipo más
  último pago suman el total.
- La fecha del contrato entra como parámetro, sin reloj en el dominio, y la validez se cuenta en
  días naturales.
- Los métodos que cambian el encargo siguen comprobando el bloqueo, y no se puede marcar dos veces.
- El dominio no importa otras capas, y el diff no lleva ningún email ni IBAN.
- Que el constructor admita todavía «PDF generado» sin PDF está asignado a T3, y el código de
  producción no marca encargos aún.
