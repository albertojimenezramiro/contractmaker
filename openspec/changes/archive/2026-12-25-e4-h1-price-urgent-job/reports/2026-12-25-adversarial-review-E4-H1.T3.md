# Revisión adversarial de E4-H1.T3

- **Fecha:** 25/12/2026.
- **Veredicto:** PASS. Sin Blockers ni Majors.
- **Rango revisado:** `61cb15b..1fd051e`. No incluye `61cb15b`, el merge de `main`: la resolución de su conflicto en
  `tests/integration/test_durability.py` no se ha revisado.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` sobre `1fd051e` | En verde: 1384 tests, cobertura del 99 %, Ruff, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` sobre `1fd051e` | En verde: 28 tests |
| Búsqueda de emails e IBAN en las líneas añadidas del diff | Ninguno |

La revisión no repitió el recorrido a mano de CA-1 a CA-12 ni la medición de RNF-5.

## Hallazgos

### AR-1 (Minor, confirmado): el test de desmarcar no comprobaba que se guardara en disco

El test volvía a abrir la página en el mismo proceso, y `OpenJobs` devuelve el encargo que tiene en memoria. Una
casilla que no guardara al desmarcar solo la detectaba `./tests-browser.sh`.

**Corregido** (`28f2500`): el test lee el encargo con un repositorio nuevo. Con ese mutante, falla.

### AR-2 (Minor, confirmado): ningún test protege todavía `unless_locked()` en la casilla

Sin esa línea, marcar «Urgente» en una ventana atrasada de un encargo con el PDF generado daría un error que nadie
recoge, sin aviso. El encargo no cambiaría, porque `Job.set_rush` lo rechaza.

**Aplazado**, por decisión del usuario, a la tarea 4.3 (E4-H1.T4), que ya prevé ese test: se verá fallar quitando
`unless_locked()`.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Desmarcar no guarda (`retry()` en vez de `save()`) | sí | Superviviente en `tests/ui` y muerto en `tests/browser`; muerto en `tests/ui` tras AR-1 |
| Quitar `unless_locked()` de la casilla | sí, con `tests/ui` | Superviviente (AR-2) |
| Mostrar la línea del recargo según el importe y no según la marca | sí | Muerto |
| Repintar la página en cada guardado | sí | Muerto |
| Etiqueta del recargo de 1500 px de ancho | sí | Muerto |
| Quitar `tabindex` o `READ_ONLY_CLASS` con PDF | no, razonado | Muerto |
| Cambiar el orden de la línea del recargo | no, razonado | Muerto |
| Guardar antes de llamar a `set_rush` | no, razonado | Muerto |

Los dos tests de navegador de la tarea 3.5 nacieron en verde; los mutantes de la línea cuarta y la quinta los han
visto fallar.

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios del ticket tienen test con las cifras de CA-1 a CA-8, CA-10 y CA-12; CA-9 se prueba en su puesta al
  día y CA-11 lo cubre el test del cierre forzado de E4-H1.T2.
- La interfaz no calcula ni redondea importes, y el diff no tiene ningún `float`.
- La casilla guarda como el resto de la página: un guardado fallido avisa y conserva la marca.
- Con «PDF generado», la casilla no responde al ratón ni al teclado, y `Job.set_rush` comprueba el bloqueo.
- La interfaz no importa la persistencia; los tests citan su RF y los textos nuevos están en la guía y el catálogo.
- No hay firmas, IBAN ni emails en el diff.
- El riesgo de enviar un contrato urgente incompleto antes de E4-H2 está aceptado en `design.md` y avisado en el
  README de E4.

Hasta la tarea 4.1, la frase de `docs/interfaz.md` que dice que la casilla se pone al día con otra ventana se
adelanta al código.
