# Revisión adversarial de E3-H1.T4

- **Fecha:** 23/12/2026.
- **Veredicto:** PASS WITH GAPS. Los dos Major y un Minor están corregidos; el otro Minor queda para
  T5.
- **Rango revisado:** `63f4d5d..c97ee6b`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 988 tests, cobertura del 99 %, prueba de humo y comprobaciones de la imagen |
| Script propio sobre `ContractFolder`, en un contenedor desechable | Un solo `fsync`, el del temporal; en un directorio simulado que no distingue mayúsculas, se queda vacío (AR-1) |
| pytest completo, con un fichero mutado cada vez | 6 mutantes: 3 muertos y 3 supervivientes |

El revisor no ejecutó `./tests-browser.sh`. Con los hallazgos resueltos, `./tests.sh` pasa con 995
tests y `./tests-browser.sh`, con 16.

## Hallazgos

### AR-1 (Major, confirmado): si el cliente solo cambia en mayúsculas, se podía borrar el PDF recién generado

El PDF anterior se borraba si su nombre, como texto, era distinto del nuevo. En un directorio que no
distingue mayúsculas (SMB, exFAT, NTFS) los dos son el mismo fichero, y el encargo quedaba en «PDF
generado» sin PDF (RF-23). Desde la página no se llega hasta que E5 permita volver a preparación.

**Corregido** en `4c185a2`: no se borra si es el mismo fichero que el nuevo. Su test lo simula con un
enlace; no se ha probado en un montaje real.

### AR-2 (Major, confirmado): tras un corte de luz, el encargo podía quedar bloqueado sin su PDF

No se llevaba a disco el directorio de salida después de renombrar, y la base de datos sí queda
asegurada (RNF-7, ADR-0016). Además, ningún test notaba que faltara `file.flush()`.

**Corregido** en `efb182a`: se sincroniza el directorio antes de guardar el encargo. Si el sistema de
ficheros no admite sincronizarlo (`EINVAL`, `ENOTSUP`), el contrato se genera sin esa garantía;
cualquier otro error impide generarlo. El corte de luz no se puede probar: el test comprueba que se
sincroniza cuando ya se ha renombrado y borrado.

### AR-3 (Minor, confirmado): ningún test nota que `main.py` componga con otro diseñador

El código es correcto, pero con el diseñador de ejemplo en su lugar la suite seguiría en verde
(RF-33).

**Aceptado hasta T5:** lo cubre el test de CA-2 desde la página, que pasa por `main.py`.

### AR-4 (Minor, confirmado): el `except BaseException` no estaba probado

**Corregido** en `d923074`, con un caso de `KeyboardInterrupt`, que falla con `except Exception`.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Quitar `file.flush()` | sí | Superviviente (AR-2); muerto tras `efb182a` |
| Componer con el diseñador de ejemplo | sí | Superviviente (AR-3) |
| `except Exception` en lugar de `except BaseException` | sí | Superviviente (AR-4); muerto tras `d923074` |
| Borrar el PDF anterior antes de escribir el nuevo | sí | Muerto |
| Deshacer la marca sin el PDF que tenía | sí | Muerto |
| Borrar el anterior aunque tenga el mismo nombre | sí | Muerto |
| Quitar el `fsync` del fichero | no, razonado | Muerto |
| Marcar el encargo antes de escribir el PDF | no, razonado | Muerto |
| No borrar el temporal si hay un fallo | no, razonado | Muerto |
| La fecha en UTC y no en hora de España | no, razonado | Muerto |
| Quitar el aviso de que no hay directorio de salida | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- El orden de ADR-0023, y un fallo al componer, al escribir o al guardar, que deja el encargo en
  preparación, con su PDF anterior y listo para reintentar.
- Con dos pestañas, la segunda no cambia el encargo ni el PDF (RF-40, C-APP-2).
- El `SIGKILL` después de generar, con el componedor real.
- El reloj se lee una vez por generación, y esa fecha vale para el PDF y para el encargo.
- Sin `float` ni redondeos nuevos, capas respetadas y el filtro de `Host` sin tocar.
- En el diff, solo el email y el IBAN de ejemplo; ninguna firma.
