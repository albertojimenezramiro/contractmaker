# Revisión adversarial de E3-H3.T1

**Fecha:** 24/12/2026 \
**Veredicto:** PASS WITH GAPS, con los tres hallazgos corregidos después \
**Rango revisado:** `fa39c4c..7c08c81` (los cinco commits de las tareas 1.1 a 1.5)

Las correcciones (`585eb7b` y `ab01e7a`) no han pasado otra revisión adversarial.

## Evidencia ejecutada

- `./tests.sh` sobre `7c08c81`: 1202 tests, prueba de humo y comprobaciones de la imagen en verde.
- Mutantes, con pytest en la imagen de test.
- Un script con 19 PNG por `is_complete_png` y WeasyPrint.
- Tras corregir, `./tests.sh` sobre `ab01e7a`: 1221 tests y prueba de humo en verde.

## Hallazgos

### AR-1 — Ningún test usaba un PNG con varios bloques `IDAT` (Major, confirmado, corregido)

- **Evidencia:** `is_complete_png` comparte un descompresor entre los `IDAT`; con uno nuevo en cada
  bloque, los 1202 tests seguían en verde.
- **Fallo:** una regresión rechazaría una firma correcta repartida en varios bloques, que es lo
  habitual.
- **Corrección:** en `tests/integration/test_png.py`, un PNG con varios `IDAT`, que se acepta, y otro
  al que le falta uno intermedio, que se rechaza (`585eb7b`).

### AR-2 — Quitar la suma de control no hacía fallar ningún test (Major, confirmado, corregido)

- **Evidencia:** sin la comparación con `zlib.crc32`, los 1202 tests seguían en verde.
- **Fallo:** una firma con la cabecera o la paleta dañadas se aceptaría.
- **Corrección:** un PNG con un byte de la cabecera cambiado (`585eb7b`).
- **Corrección posterior (24/12/2026):** desde `ab01e7a`, ese caso dejó de detectar el mutante. Sumaba
  un píxel al ancho, y el PNG se rechazaba por faltarle datos aunque no se comparara la suma de control:
  los 56 tests de `test_png.py` seguían en verde sin `zlib.crc32`. Ahora resta un píxel, con lo que los
  datos sobran y solo la suma de control lo rechaza. Comprobado con el mutante, que muere en ese caso.

### AR-3 — Se aceptaba un PNG sin todas sus filas o con un formato que no existe (Minor, confirmado, corregido)

- **Evidencia:** con los bloques bien cerrados, se aceptaban un PNG sin filas o con la mitad, con
  tipo de color 5 o profundidad 3, y con paleta sin `PLTE`.
- **Fallo:** el contrato saldría con la firma a medias o sin ella.
- **Corrección:** se comprueban la cabecera, la paleta y que los datos den para todos los píxeles,
  también con entrelazado. La decisión 1 del diseño lo recoge (`ab01e7a`).

## Mutantes

| Mutante | Resultado en la revisión | Tras corregir |
|---|---|---|
| No comparar la suma de control | Superviviente (AR-2) | Muere con `585eb7b`; sobrevivía desde `ab01e7a`; muere con la corrección posterior de AR-2 |
| Descompresor nuevo en cada `IDAT` | Superviviente (AR-1) | Muere |
| Quitar la comprobación de la firma en `generate_contract` | Muere | — |
| Comprobar la firma también con el encargo bloqueado | Muere | — |
| Lanzar solo lo que falta del diseñador | Muere, con la imagen de otra sesión | Muere |
| No mirar si los datos de la imagen terminan | Muere, con la imagen de otra sesión | Muere |

El revisor razonó, sin ejecutarlos, que mueren los de ancho o alto cero, los de la detección de grises
de 16 bits y el de intercambiar los motivos en `domain/designer.py`.

## Descartados

Ninguno.

## Lo que resistió

Los scenarios del ticket, con el texto exacto de cada aviso; el encargo bloqueado, que da
`JobLockedError` aunque falte la firma; que no se escriba ni se cambie nada sin firma; la fecha, pedida
una vez al reloj; el acceso local; que no se use la firma de ejemplo con datos propios; los grises de
16 bits; las reglas del proyecto; la privacidad y la documentación.
