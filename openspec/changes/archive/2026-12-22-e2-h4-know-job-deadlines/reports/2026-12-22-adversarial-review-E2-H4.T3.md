# Revisión adversarial de E2-H4.T3

- **Fecha:** 22/12/2026.
- **Veredicto:** PASS.
- **Rango revisado:** `1c257b8..d7697ba`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 873 tests, cobertura del 99 %, Ruff, formato, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 16 tests |
| Medición propia de CA-9 con un test de Playwright de un solo uso, 10 entregables de 12 órdenes | De 76 a 118 ms |
| 5 mutantes, con toda la suite de pytest en un worktree temporal | 5 muertos |
| Búsqueda de emails, IBAN y firmas en el diff | Ninguno |

## Hallazgos

### AR-1 (Minor, confirmado): la medición de CA-9 no estaba registrada

El test de CA-9 comprueba los valores, pero no el tiempo, y `docs/prd/mediciones-rnf.md` no
tenía todavía la fila de los plazos (tarea 3.4).

**Corregido** con la fila de RNF-5 del 22/12/2026, aprobada por el usuario.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| No apuntar `JobDeadlines.refresh` con `on_save` | sí | Muerto |
| `refresh()` no actualiza el plazo de cambios | sí | Muerto |
| `refresh()` no actualiza el total de horas | sí | Muerto |
| `ROUND_CEILING` → `ROUND_HALF_UP` | sí | Muerto |
| `retry()` no avisa al salir de un campo sin cambiarlo | sí | Muerto, por tests de los importes y de `JobSaver` |
| Calcular los textos solo al construir el bloque | no, razonado | Muerto |
| El plazo de cambios muestra `turnaround_days()` | no, razonado | Muerto |
| `refresh()` vuelve a pintar el bloque | no, razonado | Superviviente probable y casi equivalente: el bloque no tiene campos; sin hallazgo |

## Descartados

Ninguno.

## Lo que resistió

- Los siete scenarios de «Los plazos del encargo se ponen al día solos» tienen test con los
  valores de su `THEN`, sin volver a cargar la página.
- Todos los caminos que cambian horas, entregables u órdenes acaban en `save()` o `retry()`,
  que avisan después de cambiar el encargo, también cuando otra pestaña ya lo ha quitado.
- No hay `float` ni redondeos nuevos, y `refresh()` solo lee del encargo.
- El recorrido de E2 (N-FUN-3) sigue su «Terminada cuando» y relee los datos con un
  repositorio nuevo.
- Queda el caso aceptado en el diseño: una pestaña no muestra lo cambiado en otra hasta que
  se guarda o se sale de un campo en ella.
