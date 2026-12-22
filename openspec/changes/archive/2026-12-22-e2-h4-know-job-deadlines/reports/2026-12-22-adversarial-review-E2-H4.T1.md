# Revisión adversarial · E2-H4.T1

**Fecha:** 22/12/2026
**Veredicto del revisor:** PASS WITH GAPS (un Major y un Minor).
**Estado tras resolverlos:** AR-1 corregido y AR-2 aceptado, los dos con la aprobación del
usuario.
**Rango revisado:** `c018b3d..9868ef2`, los tres commits con el ámbito `E2-H4.T1` de las tareas
1.1 a 1.3. Las correcciones (`20dbbcf` y `a991db5`) no pasaron por otra revisión.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `9868ef2` | verde: 848 tests, cobertura del 99 % (solo `estimate.py:105-107, 201`, fuera del diff), Ruff limpio, prueba de humo bien |
| Script en `contractmaker:test` con 8·10²⁵ + 0,01 horas a 0,00 €/h | 10²⁵ días, y no 10²⁵ + 1 (AR-2) |
| 6 mutantes ejecutados en un worktree temporal | 5 muertos y 1 superviviente (AR-1) |
| Mutante de AR-1 contra el test corregido | muerto por el caso sin entregables |
| `./tests.sh` tras las correcciones, en `a991db5` | verde: 849 tests |
| Búsqueda de emails, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Ningún test fijaba el total de horas de un encargo sin entregables · Major · Confirmado · Corregido

La spec exige 0 horas en un encargo sin entregables, y C-DOM-2, que sean `Decimal`. Sin el valor
inicial `Decimal(0)` del `sum` de `Job.total_hours`, el total pasaba a ser un `int` y los 848 tests
seguían en verde: el test que decía comprobarlo añadía un entregable con una orden a `Decimal(0)`.
El código era correcto. Ahora ese test cubre también el encargo sin entregables (`20dbbcf`).

### AR-2 · Con horas desorbitadas a 0,00 €/h, el total y el plazo se redondean en silencio · Minor · Confirmado · Aceptado

Ni la suma de `total_hours` ni la división de `turnaround_days` detectan que un `Decimal` pierde
dígitos a partir de los 28. Solo ocurre con unas 10²⁵ horas en una orden a 0,00 €/h, porque con
tarifa `set_hours` rechaza mucho antes las horas cuyo importe no cabe. Se acepta el límite:
protegerlo obliga a validarlo también al escribir las horas. El docstring de `total_hours`
prometía un total exacto y ahora dice hasta dónde lo es (`a991db5`).

## Mutantes

| Mutante | Estado |
|---|---|
| Quitar el valor inicial `Decimal(0)` del `sum` de `total_hours` | superviviente (AR-1), muerto tras la corrección |
| `ROUND_CEILING` → `ROUND_HALF_UP` en `turnaround_days` | muerto |
| No sumar las órdenes a 0,00 €/h | muerto |
| Redondear hacia arriba con `// 8 + 1` | muerto |
| Sumar solo los dos primeros entregables | muerto |
| `2 * d` → `d + 5` en `revision_days` | muerto, solo por `test_job.py` |
| Truncar en vez de redondear hacia arriba | muerto (razonado, sin ejecutar) |
| Cambiar las 8 horas por día | muerto (razonado, sin ejecutar) |
| `ROUND_CEILING` → `ROUND_UP` | equivalente: las horas no son negativas (razonado) |

## Lo que resistió

- Los 10 scenarios de `calculations` tienen test con el valor exacto de su `THEN`, y están los
  casos de dominio de CA-6 y CA-7.
- Sin `float`; el redondeo del plazo está solo en `calculation.py`, con el `ROUND_CEILING` de
  ADR-0012.
- Los métodos nuevos solo leen: no guardan nada ni cambian el encargo.
- El dominio no importa otras capas, los nombres son los del glosario y los tests citan su RF.
- Ningún hallazgo descartado.
