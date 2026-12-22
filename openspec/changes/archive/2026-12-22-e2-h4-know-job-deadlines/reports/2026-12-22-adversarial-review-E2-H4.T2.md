# Revisión adversarial de E2-H4.T2

- **Fecha:** 22/12/2026.
- **Veredicto:** PASS.
- **Rango revisado:** `3815299..dfa18ab`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 863 tests, cobertura del 99 %, Ruff, formato, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 16 tests |
| 5 mutantes, con los tres niveles de pytest en un worktree temporal | 3 muertos y 2 supervivientes (AR-1) |
| Búsqueda de emails, IBAN y firmas en el diff | Ninguno |

El revisor no repitió el recorrido a mano de N-FUN-2 ni la revisión de capturas de C-UI-6:
de esas dos comprobaciones consta lo que dicen las notas de la tarea 2.5.

## Hallazgos

### AR-1 (Minor, confirmado): ningún test fijaba el plural de unas horas cercanas a 1

`formats.py`, `format_total_hours`: con `int(hours) == 1` o `0 < hours <= 1` en lugar de
`hours == 1`, los tests seguían en verde, y «1,5 hora» o «0,5 hora» no se habrían detectado.

**Corregido** en `0a90bf0`, con los casos «0,5 horas» y «1,5 horas»; cada mutante hace
fallar ahora uno de ellos.

### AR-2 (Pregunta, dudoso): el total de horas no lleva separador de miles

«3703,5 horas» junto a importes como «1.234,56 €», sin que la spec ni la guía de interfaz
dijeran qué hacer.

**Decidido** por el usuario: se queda sin separador, y la spec de `estimates` lo dice
(`c4f8731`).

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| `hours == 1` → `int(hours) == 1` | sí | Superviviente (AR-1), muerto tras `0a90bf0` |
| `hours == 1` → `0 < hours <= 1` | sí | Superviviente (AR-1), muerto tras `0a90bf0` |
| `days == 1` → `days <= 1` | sí | Muerto |
| El plazo de cambios muestra `turnaround_days()` | sí | Muerto |
| Quitar `JobDeadlines(job)` de la página | sí | Muerto |
| Quitar el «0» de cero horas | no, razonado | Muerto |
| Intercambiar etiquetas o filas | no, razonado | Muerto |
| Quitar `AMOUNT_CLASSES` | no, razonado | Muerto |
| Poner el bloque delante de `JobAmounts` | no, razonado | Muerto |
| Quitar `text-h6` del título | no, razonado | Superviviente cosmético, sin hallazgo |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de CA-1, CA-2, CA-4 y CA-8 tienen test con los valores exactos de su `THEN`.
- No hay `float` ni redondeos nuevos: `formats.py` solo escribe texto.
- El bloque solo lee del encargo: no guarda ni modifica nada.
- El dominio no importa otras capas, los tests citan su RF o RNF y la guía de interfaz se
  cumple.
- No hay desplazamiento horizontal a 1366 × 768 con valores largos.
- Los plazos no se recalculan todavía al cambiar horas: es E2-H4.T3, así que la rama no se
  debe fusionar antes.
