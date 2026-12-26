# Revisión adversarial de E6-H2.T3 · Poner el plazo de cambios en la página

- **Fecha:** 2026-12-26
- **Veredicto:** PASS (sin hallazgos Blocker ni Major)
- **Rango revisado:** `b8449b7..f0822d9`

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` (en `f0822d9`) | Verde: lint, formato, 1674 tests, cobertura del 99 %, pruebas de humo y comprobaciones de la imagen |
| `./tests-browser.sh` (en un worktree temporal, sin mutantes) | Verde: 29 tests |
| `./tests.sh tests/ui -x` con cada uno de 5 mutantes | 4 muertos, 1 superviviente |

## Hallazgos

### AR-1 · Ningún test fija la corrección que pide el campo del plazo de cambios (Minor, confirmado)

- **Evidencia:** en `contractmaker/ui/agreed_days.py`, cambiar `Correction("el plazo de cambios", (), (2,))` por
  `Correction("el plazo de realización", (), (2,))` deja en verde los tests de `tests/ui`. Ningún test busca
  «Corrige el plazo de cambios.».
- **Escenario de fallo:** con un `0` en el plazo de cambios de un encargo no urgente, el aviso podría pedir que se
  corrija el plazo de realización, que ese encargo no tiene, sin que ningún test lo notara. El código actual es
  correcto.
- **Decisión:** se deja para la tarea 4.2 (CA-9, E6-H2.T4). Su test compara el texto exacto del aviso, y la revisión
  de T4 vuelve a pasar este mutante.

## Mutantes

El superviviente no se pasó por `tests/domain` ni `tests/integration`.

| Mutante | Ejecutado | Estado |
|---|---|---|
| `refresh()` no limpia el campo cuando el encargo deja de admitirlo | Sí | Muerto |
| `_leave()` no comprueba si el encargo aún admite el plazo | Sí | Muerto |
| El campo de cambios se puede escribir con «PDF generado» | Sí | Muerto |
| La corrección del plazo de cambios nombra el de realización | Sí | **Superviviente** (AR-1) |
| `_leave()` no guarda | Sí | Muerto |
| El campo de cambios sale también en un encargo urgente | No, razonado | Muerto |
| El campo de cambios lee o escribe el plazo de realización | No, razonado | Muerto |
| El campo vacío se rellena con el calculado | No, razonado | Muerto |

## Lo que resistió

- Los scenarios de «Plazo de cambios acordado en la página», el modificado de solo lectura, CA-11, CA-17 y CA-18
  tienen un test que comprueba su `THEN`. Los de CA-9, CA-10, CA-12 a CA-16 y el del cambio de proyecto en una
  ventana atrasada son de T4.
- La refactorización del campo común (`1cff5b7`) no toca ningún test y mueve la misma lógica.
- Los tests anteriores modificados solo añaden el campo nuevo a sus listas; el de navegador escribe solo en los
  campos visibles.
- Guardado al salir del campo y su reintento, bloqueo con «PDF generado», ventana atrasada, campo oculto con un valor
  no válido y valores límite.
- El dominio no cambia, no hay `float` ni cálculos de importes, los estados del catálogo coinciden y el diff no trae
  firmas, IBAN ni emails.

Hasta la tarea 4.1 todavía se puede generar un contrato con menos días de cambios que de realización: la rama no debe
fusionarse antes de T4.
