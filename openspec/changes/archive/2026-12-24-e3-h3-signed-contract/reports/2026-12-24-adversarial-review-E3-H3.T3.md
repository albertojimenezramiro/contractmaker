# Revisión adversarial · E3-H3.T3

**Fecha:** 24/12/2026 · **Veredicto:** PASS

Subagente `code-reviewer`, sin el contexto de la implementación, sobre `1043255..ab20f0d`. El rango no toca
código de producción.

## Evidencia ejecutada

- `./tests.sh` sobre `ab20f0d`: 1287 tests, 99 % de cobertura, prueba de humo y comprobaciones de la imagen
  de producción, en verde.
- Contratos de 1 a 10 entregables con los textos más largos: 8 páginas cada uno, sin importes con punto
  decimal ni fechas ISO.
- 7 mutantes, contra el recorrido, `test_png.py` y, los que sobrevivieron, `test_contract_pdf.py` y
  `test_contract_generation.py`; no contra `./tests.sh` entero.
- No se repitió la medición de RNF-5.

## Hallazgos

Los dos, confirmados.

### AR-6 · El recorrido de E3 no comprobaba las líneas del presupuesto ni las horas guardadas, y citaba RF que no comprobaba (Minor)

Tres mutantes de la plantilla dejaban el recorrido en verde, aunque morían en los tests de integración. Citaba
RF-34 y RF-36 sin ninguna aserción.

**Resolución** (`b05ab98`, aprobada por el usuario): el recorrido compara las filas del presupuesto y las horas
guardadas, y comprueba que la página no ofrece escribir el texto ni enviar. Después, los mutantes del
presupuesto con una sola línea y del total en la fila «Anticipo», y un botón «Enviar» añadido, hacen fallar el
recorrido. La posición de la firma queda para los tests de maquetación.

### AR-7 · La revisión de RNF-10 en la interfaz no estaba anotada, y E3 era el último plazo (Question)

**Resolución** (`4cbef9c`, aprobada por el usuario): se hizo la revisión. RNF-10 no cumple en la interfaz, por
la página de error de una dirección que no existe y por la cabecera del calendario. Está en
`docs/prd/mediciones-rnf.md` y, como Bug pendiente, en el README de E3 (N-VER-2).

## Mutantes

| Mutante | Dónde | Estado |
|---|---|---|
| No comparar la suma de control | `configuration/png.py` | Muerto, solo por el caso corregido en `f55b435` |
| Validez de un día más | `domain/calculation.py` | Muerto, por el recorrido |
| Guardar otro nombre de PDF | `persistence/sqlite_repository.py` | Muerto, por el recorrido |
| `is_locked` siempre falso | `domain/job.py` | Muerto, por el recorrido |
| Presupuesto solo con su primera línea | `contract_pdf/template.html` | Muerto en integración; en el recorrido, tras AR-6 |
| Total en la fila «Anticipo» | `contract_pdf/template.html` | Muerto en integración; en el recorrido, tras AR-6 |
| Firma en la celda del cliente | `contract_pdf/template.html` | Muerto en integración; sobrevive al recorrido |

## Lo que resistió

CA-8, con su fila de fecha, condiciones, commit y resultado; N-VER-3; el traslado de los pasos de
`test_e2_journey.py` a `estimate_steps.py`; la corrección de `test_png.py`; las páginas de RNF-4; las reglas
del proyecto y la privacidad del diff.

La corrección de AR-6 no ha pasado una segunda revisión adversarial.
