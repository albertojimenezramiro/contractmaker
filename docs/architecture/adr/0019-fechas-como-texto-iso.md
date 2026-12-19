# ADR-0019 · Las fechas se guardan como texto ISO

**Fecha:** 19/12/2026 · **Estado:** Aceptado · **Decisión:** D-15 · **Nivel:** Transversal

## Contexto

Viene impuesta por el código existente: se decidió en el diseño de E1-1 (decisión 5),
con la fecha de comienzo, y se registra aquí porque la seguirán las fechas que se
guarden después, como la del último PDF (E3) o las de los plazos.

## Decisión

- Una fecha se guarda en una columna `TEXT` como «aaaa-mm-dd» (`date.isoformat()`), y
  se lee con `date.fromisoformat()`. Una fecha vacía es `NULL`.
- El orden alfabético de ese texto es el cronológico, así que SQLite puede ordenar y
  comparar fechas sin convertirlas.
- El formato guardado no depende del de la pantalla («dd/mm/aaaa», RNF-10): la
  conversión entre los dos la hace el dominio (`domain/formats.py`).
- Es la misma idea que ADR-0012 para las cantidades: un texto exacto, legible en la
  base de datos y sin conversiones propias del motor.

## Qué haría cambiar la decisión

Que haga falta guardar una hora además del día (por ejemplo, el instante exacto de
generar un PDF): entonces se decide su formato y su zona horaria, que hoy no se guardan.
