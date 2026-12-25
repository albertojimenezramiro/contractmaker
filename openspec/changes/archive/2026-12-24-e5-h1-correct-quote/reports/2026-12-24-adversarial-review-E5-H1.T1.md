# Revisión adversarial de E5-H1.T1

- **Fecha:** 24/12/2026.
- **Veredicto:** PASS. Ningún Blocker ni Major; los tres Minor están corregidos.
- **Rango revisado:** `35b7c7b..bf98c83`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 1160 tests, cobertura del 99 %, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 24 tests |
| Sonda en Chromium: doble clic en «Poner en preparación» cada 75 px de desplazamiento | 51 posiciones; en todas el encargo queda «en preparación» y ningún dato cambia |
| Sonda en Chromium: qué hay sobre el centro del botón en 80 posiciones | Nada lo tapa; sin `z-10`, queda tapado en 38 |

## Hallazgos

### AR-1 (Minor, confirmado): ningún test detectaba que el botón atendiera los dos clics de un doble clic

Sin `NOT_THE_SECOND_CLICK` en el botón de `Notice`, pasaban los tests de pytest y los del navegador. La decisión 3
del diseño promete que solo atiende el primero.

**Corregido** en `d6a9222`. El mutante muere.

### AR-2 (Minor, confirmado): ningún test detectaba que los campos taparan el botón al desplazarse

Sin `z-10` en `PdfGeneratedNotice`, todo pasaba y el botón quedaba tapado a media página (RF-40).

**Corregido** en `d59e0fc`, con un test de navegador que desplaza la página cada 25 px. El mutante muere.

### AR-3 (Minor, confirmado): faltaban la documentación y el registro del ticket

Las tareas 1.4 y 1.5 estaban sin hacer cuando se revisó.

**Corregido** en `adc204d` (guía de interfaz y README de E5, aprobados por el usuario) y en las notas de la
tarea 1.5.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Quitar `NOT_THE_SECOND_CLICK` del botón de `Notice` | sí | Superviviente (AR-1); muerto tras la corrección |
| Quitar `z-10` de `PdfGeneratedNotice` | sí | Superviviente (AR-2); muerto tras la corrección |
| Quitar `mark_pdf_generated(previous)` si falla el guardado | sí | Muerto |
| Quitar la cuenta del cambio al reabrir | sí | Muerto |
| Quitar `if not job.is_locked: return` | sí | Muerto |
| Quitar `_failure_area.clear()` | sí | Muerto |
| `BaseException` → `JobNotSavedError` en `reopen` | no, razonado | Muerto |
| Quitar `_repository.save(job)` en `reopen` | no, razonado | Muerto |
| Quitar `_on_reopened()` | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de CA-1 a CA-5 y CA-14 tienen test que comprueba su `THEN`.
- El estado y el último PDF sobreviven a `SIGKILL` justo después de reabrir.
- Si no se puede guardar, el encargo sigue bloqueado en la página, en otra ventana y en lo guardado.
- Una ventana atrasada ni guarda ni deshace nada, y los campos de solo lectura no devuelven valores antiguos.
- El dominio no cambia, la interfaz usa `OpenJobs` y no hay emails ni IBAN en el diff.
- Límite ya aceptado en el diseño: una ventana atrasada puede reabrir un encargo que otra ya corrigió y volvió a
  generar; la página se repinta con los datos actuales y el PDF no cambia hasta generar.
