# ADR-0012 · Horas, tarifas e importes en `Decimal`, guardados como texto en SQLite

**Fecha:** 07/12/2026 · **Estado:** Aceptado · **Decisión:** D-9 · **Nivel:** Transversal

## Contexto

Hay que decidir cómo se representan, se calculan, se redondean y se guardan las
cantidades que entran en un cálculo. La revisión adversarial del 07/12/2026 amplió la
decisión de «importes» a horas, tarifas e importes (H-10 de
[los hallazgos](../hallazgos-decisiones.md)), porque las horas deciden importes y plazos,
y adelantó su plazo a antes de E1 (H-9), porque E1 ya guarda tarifas y el esquema está
versionado desde la iteración 0.

Lo que pide el PRD: RF-15, importe de cada orden = horas × tarifa, redondeado al
céntimo con el medio céntimo hacia arriba (0,33 h × 22,50 €/h = 7,43 €); RF-17, el
entregable suma los importes ya redondeados de sus órdenes, el subtotal suma los
entregables, el IVA es el 21 % del subtotal más el recargo, el anticipo el 50 % del
total, todos redondeados igual, y el último pago es el total menos el anticipo, de modo
que suman el total exacto; RF-37, recargo del 50 % del subtotal si es urgente; RF-18,
plazo = total de horas ÷ 8 redondeado hacia arriba (33,2 h dan 5 días y 32 h dan 4);
RF-14 y RF-16, horas y tarifas con hasta 2 decimales; RNF-3, 0 diferencias en céntimos y
en días con los contratos de referencia.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — dominio aislado; F-5 — que se pueda probar
bien; F-8 — exacto al céntimo, con el medio céntimo hacia arriba.
Decisiones previas que limitan: ADR-0003 — los cálculos son del dominio; ADR-0004 —
Python 3.14; ADR-0006 — SQLite, sin tipo decimal, y una columna `NUMERIC` puede
convertir valores; ADR-0009 — las tarifas llegan del TOML como `Decimal`; ADR-0010 — la
entrada se escribe en español y la interpreta la aplicación.
Condiciones que debe respetar: D-9 — aritmética decimal exacta y que se guarde sin
perder exactitud; D-11 — que siga abierta.

`float` queda descartado: con horas de 0,01 a 3,99 y cuatro tarifas, 218 de unos 1.600
productos dan otro céntimo (0,03 h × 22,50 €/h da `0.6749999…` y sale 0,67 € en lugar
de 0,68 €).

## Opciones consideradas

### A. `Decimal` en todo el dominio y texto en SQLite

Horas, tarifas e importes son `decimal.Decimal`; se redondea con
`quantize(Decimal("0.01"), ROUND_HALF_UP)` solo donde lo dice el PRD; en SQLite, columnas
`TEXT` con el texto del decimal.

- **A favor:** F-8, exacto por construcción, y `ROUND_HALF_UP` es la regla del PRD;
  F-1, sin conversiones: el TOML ya da `Decimal`, la entrada en español se convierte
  directamente y la prueba de concepto de D-4 ya lo usaba; F-5, los ejemplos del PRD se
  escriben tal cual en los tests.
- **En contra:** SQL no puede sumar ni comparar esas columnas como números; hay que
  construir siempre desde texto, nunca desde `float`.

### B. Enteros en todo: céntimos y centésimas de hora

- **A favor:** F-8, exacto; SQLite guarda `INTEGER` de forma nativa y SQL podría sumar.
- **En contra:** F-1 y F-5, cada operación lleva escalas y redondeos escritos a mano,
  porcentajes incluidos, que es donde aparecen los errores de un céntimo; el código deja
  de parecerse a las reglas del PRD; conversiones en la entrada, la pantalla y el PDF.

### C. `Decimal` en el dominio y enteros en SQLite

- **A favor:** F-8; SQL podría sumar.
- **En contra:** F-1, una capa de conversión que no aporta nada mientras no haga falta
  sumar en SQL, y esa suma repetiría reglas del dominio (H-12).

## Decisión

A: `Decimal` en todo el dominio y texto en SQLite. El motivo principal es F-8 con F-1:
`Decimal` con `ROUND_HALF_UP` es literalmente la regla del PRD, sin escalas que
mantener, y guardar el texto del decimal cumple la condición del mapa sin conversiones.

- **`Decimal` a secas**, sin tipos propios para horas, tarifas o importes.
- **Un solo módulo de cálculo en el dominio** con la función de redondear al céntimo y
  las constantes `VAT_RATE = Decimal("0.21")`, `RUSH_SURCHARGE_RATE = Decimal("0.50")`
  y `DEPOSIT_RATE = Decimal("0.50")`. Nadie más redondea. Se redondea solo donde lo
  dice el PRD: el importe de cada orden, el recargo, el IVA y el anticipo; el último
  pago es la resta, sin redondeo.
- **Plazo:** `(horas / 8).to_integral_value(ROUND_CEILING)`; una cantidad con 2
  decimales entre 8 da siempre un decimal exacto.
- **Validación en la entrada:** horas y tarifas no negativas y con 2 decimales como
  mucho, con la misma validación para lo que llega de la interfaz (en español) y del
  TOML (ADR-0009).
- **Nunca desde `float`:** el contexto de `decimal` activa la trampa `FloatOperation`,
  que convierte en excepción construir un `Decimal` a partir de un `float` o compararlos.
- **En SQLite:** horas y tarifas en columnas `TEXT` con el texto del `Decimal`
  (`"22.50"`, `"0.33"`), que el repositorio reconstruye con `Decimal(texto)`. Los
  importes calculados no se guardan: se recalculan. El total de la lista se decide en
  H-12.

B o C serían la opción correcta si hiciera falta sumar importes en SQL, por ejemplo si
calcular en el dominio no permitiera cumplir RNF-6.

## Consecuencias

- **Buenas:** los cálculos son exactos y coinciden con los ejemplos del PRD; el código
  se lee como las reglas; las cantidades pasan del TOML, la entrada, el dominio y la base
  de datos sin cambiar de representación; un `float` colado falla en los tests.
- **Malas:**
  - SQL no puede sumar ni filtrar por importes; cualquier total lo calcula el dominio;
  - el texto guardado tiene que ser siempre el canónico del `Decimal`, o dos valores
    iguales podrían guardarse distinto (`"22.5"` y `"22.50"`); el repositorio lo
    normaliza a 2 decimales.
- **Sobre las decisiones aplazadas:**
  - D-11: queda abierta; recibe importes ya calculados y solo los formatea en español.
  - H-12 (D-5): no lo cierra, pero lo encamina: el total de la lista lo calcula el
    dominio, porque SQL no suma texto.

## Qué haría cambiar la decisión

Que la medición de RNF-6 en la iteración 0 supere los 2 segundos por calcular los totales
en el dominio y la salida pase por agregar en SQL; o que aparezca un requisito con más de
2 decimales o con otra regla de redondeo.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Con `Decimal` y `ROUND_HALF_UP` salen exactos los ejemplos del PRD: RF-15 (15,40 € y 7,43 €), RF-17 (77,78 / 448,18 / 224,09 / 224,09 y 21,53 / 124,03 / 62,02 / 62,01), RF-37 (185,20 / 116,68 / 672,28 / 336,14 / 336,14) y RF-18 (5 y 4 días) | ejecución en `python:3.14-slim` (Python 3.14.10) | 07/12/2026 |
| Con `float`, 218 de unos 1.600 productos de horas por tarifa dan otro céntimo; 0,03 h × 22,50 €/h da 0,67 € en lugar de 0,68 € | ejecución en el equipo | 07/12/2026 |
| En SQLite 3.46.1, `"22.50"` en una columna `TEXT` vuelve como `'22.50'` (`text`); en una `NUMERIC`, como `22.5` (`real`) | ejecución en `python:3.14-slim` | 07/12/2026 |
| Con la trampa `FloatOperation` activa, `Decimal(0.1)` y comparar un `Decimal` con un `float` lanzan excepción | ejecución en `python:3.14-slim` | 07/12/2026 |

- **No comprobado:** nada decisivo; la medición de RNF-6 con los totales calculados en
  el dominio se hace en la iteración 0 (H-12).
