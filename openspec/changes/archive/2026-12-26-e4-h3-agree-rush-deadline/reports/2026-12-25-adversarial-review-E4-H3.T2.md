# Revisión adversarial de E4-H3.T2

- **Fecha:** 25/12/2026.
- **Veredicto:** PASS WITH GAPS. El único Major (AR-1) está corregido.
- **Rango revisado:** `bc8116e..1208e3f`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `1208e3f` | En verde: 1424 tests, cobertura del 99 % (`contractmaker/persistence/`, 100 %), prueba de humo y comprobaciones de la imagen |
| `./tests.sh` con el mutante del límite, suite completa | En verde: sobrevive |
| `./tests.sh tests/integration` con 3 mutantes | Los 3 muertos |

No se ejecutó `./tests-browser.sh`: el diff no toca código de interfaz.

## Hallazgos

### AR-1 (Major, confirmado): ningún test comprobaba que la base de datos admite un plazo de 1 día

La migración 8 pone `CHECK (agreed_turnaround_days >= 1)`, pero los tests solo probaban que rechaza el 0:
todos los que guardaban un plazo usaban 3 días. Con `> 1`, acordar 1 día habría fallado al guardar sin el
aviso de «no se ha podido guardar», y corregirlo tras publicar la migración habría exigido otra. El código
entregado era correcto.

**Corregido** (`5902526`): `test_the_agreed_turnaround_is_kept_when_added` guarda también 1 y 9999 días, con
los dos repositorios. El mutante muere.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| `CHECK (... >= 1)` por `> 1` | sí | Superviviente; muerto tras AR-1 |
| El `UPDATE` conserva el plazo antiguo al quitarlo | sí | Muerto |
| Guardar el plazo solo si el encargo es urgente | sí | Muerto |
| No copiar el plazo en el repositorio en memoria | sí | Muerto |
| Quitar el `CHECK` entero | no, razonado | Muerto |
| Columna con `DEFAULT 1` en vez de `NULL` | no, razonado | Muerto |
| No pasar el plazo a `Job` al leer | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Los tres scenarios de «El plazo de realización acordado se conserva» y los dos de migración que cambian
  tienen un test que comprueba su `THEN`.
- La columna va en el mismo `UPSERT` y la misma transacción que el resto del encargo.
- La migración es nueva y va al final; el test parte de la versión 7 y comprueba la copia previa, los datos,
  las horas, la urgencia y las claves foráneas.
- Un encargo con «PDF generado» se lee con su plazo y sigue rechazando cambios, con los dos repositorios.
- No hay `float`, redondeos ni fechas nuevas, y en el diff solo hay datos de ejemplo.
