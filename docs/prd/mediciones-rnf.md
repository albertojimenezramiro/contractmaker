# Mediciones de los RNF

Registro de las mediciones manuales de los requisitos no funcionales. ADR-0010 deja fuera
de los tests las que piden una persona, un dispositivo o una revisión visual: se miden
como dice el PRD y se anotan aquí, con la fecha y el resultado de cada una. Las
mediciones de M-1, M-2 y RNF-2, que salen de preparar ofertas, están en
[mediciones-metricas.md](mediciones-metricas.md).

Las reglas son las del PRD. Si este documento y el PRD discrepan, manda el PRD.

## Cómo se anota

- Cada medición es una fila con la fecha, la condición concreta (equipo, navegador y
  commit de la herramienta), el resultado y si cumple el umbral.
- Las filas no se borran: si una medición se repite, se añade otra fila.
- Si una medición no cumple, se aplica el disparador del ADR que la pide y se anota qué
  se hizo.

## RNF-6 — Capacidad de la lista

- **Métrica:** tiempo hasta ver la lista de encargos completa.
- **Umbral:** 2 segundos o menos.
- **Condición:** 500 encargos.
- **Cómo se mide:** con cronómetro y 500 encargos de prueba cargados.
- **Cuándo:** en I0, con la lista mínima, sin importes. Se repite cuando E2 añada el
  total de cada encargo a la lista (ADR-0016).

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|

## RNF-8 — Sin acceso desde internet

- **Métrica:** intentos de abrir la herramienta desde fuera de la red local del
  diseñador que lo consiguen.
- **Umbral:** 0.
- **Condición:** la herramienta arrancada de la forma documentada en el equipo del
  diseñador.
- **Cómo se mide:** con la herramienta arrancada, intentar abrirla desde un dispositivo
  fuera de la red local, por ejemplo un móvil con datos móviles.

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|

## RNF-10 — Idioma y formatos

- **Métrica:** textos y formatos que no están en castellano o en formato español.
- **Umbral:** 0. La interfaz y el contrato van en castellano, los importes como
  «1.234,56 €» y las fechas como «dd/mm/aaaa».
- **Condición:** toda la interfaz y todo el PDF.
- **Cómo se mide:** revisión visual.
- **Cuándo:** en I0, la regla de ADR-0010 de que ningún campo depende del idioma del
  navegador, con una prueba de concepto y un navegador en inglés, porque la pantalla de
  I0 no tiene campos de números ni de fechas. La revisión de toda la interfaz y del PDF,
  en E1 a E3.

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|
