# Revisión adversarial · E2-H1.T4

**Fecha:** 21/12/2026
**Veredicto del revisor:** PASS WITH GAPS (dos Major y dos Minor, sin Blocker).
**Estado tras resolverlos:** los cuatro hallazgos están cerrados con la aprobación del usuario: AR-1 a
AR-3 con tests, y AR-4 con una nota en el backlog de E3. Los tests nuevos no pasaron por otra revisión.
**Rango revisado:** `02dbb20..d33e0fd`, los ocho commits del ticket con el ámbito `E2-H1.T4`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `d33e0fd` | verde: 686 tests, cobertura del 100 %, prueba de humo y comprobaciones de la imagen bien |
| `./tests-browser.sh` en `d33e0fd` | verde: 9 tests |
| 6 mutantes ejecutados en un worktree temporal | 3 muertos y 3 supervivientes (AR-1, AR-2 y AR-3); un séptimo mutante, el de la tarea 4.7, razonado |
| `./tests.sh` y `./tests-browser.sh` tras las correcciones | verdes: 690 tests y 9 |
| Búsqueda de `@`, IBAN y firmas en el diff | no hay ninguno |

## Hallazgos

### AR-1 · Ningún test detectaba que la rejilla se volviera a dibujar al recalcular · Major · Confirmado · Corregido

Cambiar `self._amount.set_value(...)` por `self._drawn = None; self.refresh()` en `_change_hours`
dejaba verdes los 686 tests y los 9 de navegador. El ticket y el diseño piden probar que escribir en
dos órdenes seguidas no pierde lo escrito, y el test de interfaz volvía a buscar los campos en cada
llamada, mientras que el de navegador comprobaba el foco antes de que llegara la respuesta del
servidor.

**Decisión del usuario:** dos tests. **Corrección:** un test de interfaz que guarda las filas y los
campos antes de escribir y comprueba que son los mismos después, y el de navegador teclea «2» justo
después del Tab y comprueba que el texto y el foco se conservan cuando llega el recálculo. El
mutante muere en las dos suites (`3489ecd`).

### AR-2 · Ningún test comprobaba que la fila supiera las horas que acababa de escribir · Major · Confirmado · Corregido

Quitar `= self._known` en `_take` dejaba los 686 tests en verde. Con ese mutante, la pestaña A escribe
8, la B escribe 7 en la misma orden y, al pasar A por el campo sin tocarlo, guarda 8 y pisa el 7 sin
avisar; además, cada salida del campo guardaba de más.

**Decisión del usuario:** dos tests. **Corrección:** uno con una pestaña, que cuenta los guardados al
salir otra vez del campo y al escribir lo mismo, y otro con dos pestañas, donde en disco queda el 7
(`9b3161a`).

### AR-3 · El `hide_error()` del camino de éxito no tenía quien lo fijara · Minor · Confirmado · Corregido

Quitarlo dejaba los tests en verde porque NiceGUI quita el error al cambiar el valor del campo. Solo
importa si queda un error puesto cuando el texto ya ha cambiado. **Decisión del usuario:** un test con
el error puesto a mano. **Corrección:** el test lo pone después de cambiar el valor, y falla sin la
llamada (`9b3161a`).

### AR-4 · Sin nota en E3 para los campos de horas con «PDF generado» · Minor · Dudoso · Corregido

Con un encargo bloqueado, `set_hours` lanzaría `JobLockedError`, que la fila no captura, y la página
mostraría lo escrito sin avisar. Hoy no puede pasar, porque ningún encargo llega a ese estado. Las
historias anteriores dejaron su nota en el README de E3 y E2-H1 no la tenía.

**Decisión del usuario:** añadirla. **Corrección:** sección «Pendiente de E2-H1» en
`docs/backlog/E3-generar-contrato-pdf/README.md`.

## Mutantes

| Mutante | Estado |
|---|---|
| No actualizar el importe del entregable al cambiar las horas | muerto (8 tests) |
| No actualizar `_known` tras cambiar las horas | superviviente; muerto tras AR-2 |
| Quitar `if line is None: return` | muerto |
| Quitar `self._saver.retry()` cuando las horas no cambian | muerto |
| Quitar `hide_error()` en el camino de éxito | superviviente; muerto tras AR-3 |
| Volver a dibujar la rejilla en cada cambio de horas | superviviente en las dos suites; muerto tras AR-1 |
| Quitar `self._saver.save()`; `HOURS_TOO_BIG` por `str(error)`; quitar `on_removed`; quitar la actualización de `Amount.set_value`; quitar `input-class` o `inputmode` | muertos (razonados) |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de T4 de `estimates`, `jobs` y `job-storage` tiene su test, que comprueba el `THEN` y
  también el disco; CA-12 tiene su test de `SIGKILL` desde T2.
- Ningún `float`: el texto pasa por `parse_hours` y `validate_quantity`, y la interfaz no redondea.
- Se guarda al salir del campo; si falla, sale el aviso y salir de cualquier campo de horas reintenta.
- El dominio no importa nada de la interfaz; las funciones nuevas llevan anotaciones de tipo y los
  tests citan su RF, RNF o ADR.
- El cambio de `docs/interfaz.md` es el que aprobó el usuario.
- Ni emails, ni IBAN, ni firmas en el diff.
