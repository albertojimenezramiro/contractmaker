# Revisión adversarial de E4-H1.T2

- **Fecha:** 25/12/2026.
- **Veredicto:** PASS WITH GAPS. El único Major (AR-1) está corregido.
- **Rango revisado:** `cfba1a7..c8d5d41`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `c8d5d41` | En verde: 1185 tests, cobertura del 99 % (persistencia, 100 %), Ruff y prueba de humo |
| `./tests.sh tests/integration` con los mutantes M1 a M4 | Muertos los cuatro |
| `./tests.sh` con el mutante M5 | Superviviente |

No se ejecutó `./tests-browser.sh`: el diff no toca código de interfaz.

## Hallazgos

### AR-1 (Major, confirmado): ningún test leía del repositorio un encargo urgente con «PDF generado»

El código era correcto, pero, si la lectura pusiera la marca con `set_rush` después de construir el encargo, un
solo encargo urgente con el contrato generado impediría abrir la lista entera, y los 1185 tests seguirían en verde.

**Corregido** (`cae6fce`): un test con los dos repositorios lee un encargo urgente con «PDF generado», al abrirlo
y al listarlo. M5 muere.

### AR-2 (Minor, confirmado): el modelo de datos del `README.md` se quedaba en la versión 6 del esquema

**Corregido**, con la aprobación del usuario (`37e96cb`): la versión 7 dice que `Job`
guarda si es urgente.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| M1: quitar `is_rush` del `UPDATE` | sí | Muerto |
| M2: no copiar `is_rush` en el repositorio en memoria | sí | Muerto |
| M3: quitar el `CHECK (is_rush IN (0, 1))` | sí | Muerto |
| M4: `DEFAULT 1` en vez de `DEFAULT 0` | sí | Muerto |
| M5: poner la marca con `set_rush` después de construir el encargo | sí | Superviviente; muerto tras AR-1 |
| Quitar `NOT NULL` | no, razonado | Muerto |
| Escribir siempre `False` en `_to_row` | no, razonado | Muerto |
| Quitar `bool()` al leer | no, razonado | Equivalente en la práctica: `1 == True` |
| Quitar `_add_rush_mark` de `MIGRATIONS` | no, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de `job-storage` tienen un test que comprueba su `THEN`.
- La marca va en la misma transacción que el resto del encargo; la migración es nueva, con copia previa (C-DAT-1).
- Los tests de la marca se ejecutan en memoria y con SQLite (C-DAT-2).
- El total tras el cierre forzado es 672,28 € (CA-11).
- No hay firmas, IBAN ni emails en el diff.
