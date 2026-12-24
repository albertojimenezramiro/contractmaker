# Revisión adversarial de E5-H1.T2

- **Fecha:** 24/12/2026.
- **Veredicto:** PASS. Ningún Blocker ni Major; el Minor está corregido.
- **Rango revisado:** `e0ae83c..6b2cab7`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` (`6b2cab7`) | En verde: 1174 tests, cobertura del 99 %, prueba de humo y comprobaciones de la imagen |
| Siete mutantes en un worktree temporal, contra los tests de corrección, de la carpeta de salida y de `OpenJobs` | Seis muertos y un superviviente (AR-1) |
| El superviviente contra Ruff y la suite de pytest entera | En verde: 1174 tests |

Cuatro ejecuciones del revisor fallaron porque otra sesión reconstruyó la imagen `contractmaker:test`, que
entonces compartían todos los worktrees. Las descartó y las repitió con una etiqueta propia. `main` ya da a cada
worktree sus etiquetas, y la rama lo ha traído después de la revisión.

## Hallazgos

### AR-1 (Minor, confirmado): ningún test impedía borrar un PDF renombrado que conserva el número del encargo

CA-9 solo renombraba el PDF a «Enviado.pdf». Si el borrado pasara a ser el de todo `20260031 - *.pdf` menos el
nuevo, la suite entera seguía en verde, y una copia como «20260031 - Interiorismos García (enviado).pdf» se
perdería sin aviso (RF-23). El código hace lo correcto: solo borra el nombre guardado.

**Corregido** con un caso más de CA-9, con ese nombre. El mutante muere.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| No borrar el PDF anterior | sí | Muerto |
| Quitar `samefile`: borra el recién generado | sí | Muerto |
| Quitar `previous.exists()` | sí | Muerto |
| Borrar el anterior antes de escribir el nuevo | sí | Muerto |
| Borrar por número en vez de por el nombre guardado | sí | Superviviente (AR-1); muerto tras la corrección |
| Fechar el contrato con la fecha del PDF anterior | sí | Muerto |
| `reopen` olvida el último PDF | sí | Muerto |
| Bloquear el encargo antes de escribir el PDF | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de CA-6 a CA-10 tiene su test, con las tres filas de CA-8, las combinaciones de CA-9 y las dos
  causas de CA-10.
- CA-8 y CA-9 exigen que el fichero del directorio de salida sea exactamente el último generado.
- Al pasar `Composed`, `composed` y `set_clock` a `conftest.py` no se ha perdido ninguna comprobación.
- El test de interfaz de CA-10 simula solo el fallo al poner el fichero en su sitio; los demás fallos de
  escritura los cubre `test_contract_folder.py`.
- Si se interrumpe entre escribir el PDF y guardar el encargo, el anterior ya no está: aceptado en ADR-0023.
- En el diff no hay emails, IBAN ni firmas, y no cambia código de producción.
