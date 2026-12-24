# Revisión adversarial de E3-H1.T6

- **Fecha:** 23/12/2026.
- **Veredicto:** PASS WITH GAPS, en una pasada. El Major y los cinco Minor están decididos por el
  usuario: cinco arreglados y uno aceptado como límite.
- **Rango revisado:** `486b0de..422a3c6`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 1062 tests, cobertura del 99 % |
| 7 mutantes en un worktree temporal, con `tests/ui` | 4 muertos y 3 supervivientes |
| Sondas en `tests/ui` | Confirman AR-1, AR-2, AR-4 y AR-5 |
| Sondas en Chromium | Confirman AR-3 y AR-6 |

Con los hallazgos resueltos, `./tests.sh` pasa con 1068 tests y `./tests-browser.sh`, con 22. No
ha habido segunda pasada del revisor. Los tests de AR-1 a AR-4 y AR-6 se han visto fallar sin su
arreglo o con su mutante.

## Hallazgos

### AR-1 (Major, confirmado): ningún test notaba que el aviso de un PDF no guardado se borrase solo

El código era correcto. Sin olvidar el aviso anterior al volver a generar, salir de un campo
borraba el de «no se ha podido guardar el PDF» y los tests seguían en verde.

**Corregido** en `6546bfb`, con un test.

### AR-2 (Minor, confirmado): el aviso desaparecía aunque quedara un dato no válido en pantalla

Se decidía qué corregir por el error pintado bajo el campo, que se borra en cuanto cambia el texto.

**Corregido** en `1b8e59f`: se valida el texto escrito.

### AR-3 (Minor, confirmado): se podía perder el clic en «Generar contrato»

En una ventana donde la página cabe entera, al salir del campo se quitaba el aviso y el botón
subía antes de soltarlo.

**Corregido** en `b025b3a`: pulsar el botón no quita el foco al campo.

### AR-4 (Minor, confirmado): el test del orden de los datos por corregir no lo probaba

**Corregido** en `9f2e71c`: añade desde la página una orden que se pinta por encima.

### AR-5 (Minor, dudoso): en una página atrasada, el aviso numera los entregables por el encargo

Dudoso porque la spec no dice qué lista numera cuando lo guardado y lo pintado difieren.

**Aceptado** como límite y anotado en la decisión 8 de `design.md` (`da0d144`), junto con que un
entregable quitado en otra ventana se nombra sin número.

### AR-6 (Minor, confirmado): una nota de una sola palabra larga ensanchaba la página

A 1366 × 768, una nota de 140 «M» llevaba la página a 1803 px (RNF-9).

**Corregido** en `48e172a`: `Notice` parte la palabra que no cabe.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado en la revisión |
|---|---|---|---|
| Quitar `sorted` por lugar | `page_fields.py`, `corrections` | sí | Superviviente (AR-4); hoy lo mata un test |
| No olvidar el aviso anterior al volver a generar | `contract_generation.py`, `generate` | sí | Superviviente (AR-1); hoy lo mata un test |
| Dar la corrección de horas sin mirar si hay error | `estimate.py`, `EstimateLineRow` | sí | Superviviente (AR-2); el código ha cambiado |
| No descartar lo que sustituye una corrección | `contract_generation.py`, `_not_ready_text` | sí | Muerto |
| Decir solo la primera corrección | `contract_generation.py`, `_not_ready_text` | sí | Muerto |
| No actualizar el texto del aviso | `contract_generation.py`, `_bring_up_to_date` | sí | Muerto |
| No olvidar los campos borrados al tomar lo pendiente | `page_fields.py`, `take_pending` | sí | Muerto |
| No poner `_not_ready = None` tras borrar el aviso | `contract_generation.py`, `_bring_up_to_date` | no, razonado | Equivalente |

## Descartados

Ninguno.

## Lo que resistió

- CA-13: cada fila de la tabla, con su texto, sin PDF y con el encargo en preparación.
- CA-14, a los dos lados del límite.
- CA-15: fecha y horas, habiendo salido del campo o no.
- No se consigue generar con el valor anterior de un campo.
- A 1366 × 768, con el encargo de referencia, el clic mantenido 0, 100 y 200 ms genera siempre.
- Un encargo bloqueado o cambiado en otra ventana no genera otro PDF.
- El diff no añade emails, IBAN ni firmas.
