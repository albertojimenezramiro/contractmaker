# ADR-0020 · En qué nivel se prueba cada regla y con qué valores

**Fecha:** 20/12/2026 · **Estado:** Aceptado · **Decisión:** D-16 · **Nivel:** Transversal

## Contexto

ADR-0010 fija tres niveles de tests, pero no cómo se elige el nivel de cada regla ni los
valores con que se prueba. Hasta ahora se seguía un criterio sin escribir. Al repasarlo el
20/12/2026 faltaban dos casos pegados a un límite: -0,01 en las cantidades y las 23:59 en
la fecha del contrato. E2 añade reglas con umbrales, como el plazo de realización
(horas ÷ 8, hacia arriba).

## Decisión

**Nivel**

- Cada criterio de aceptación se prueba donde se observa: en la interfaz si el diseñador
  lo ve en pantalla.
- Una regla de negocio con límites, combinaciones, cálculos o estados se prueba además en
  `tests/domain`, con todos sus casos. La interfaz prueba que la regla está conectada, sin
  repetirlos.
- Lo que depende de una pieza real (SQLite, ficheros, procesos) se prueba en
  `tests/integration`.

**Valores**

- **Límites:** el último valor a un lado y el primero al otro, separados por el paso más
  pequeño que admite el dato: 1 carácter, 0,01 h, 1 céntimo, 1 día. Por ejemplo, 32 h dan
  4 días y 32,01 h dan 5.
- **Clases:** un representante de cada tipo de entrada que la regla trata distinto,
  incluidos el vacío y el no válido.
- **Errores probables:** valores que dan otro resultado con el error que se quiere
  descartar, como 05/02/2027 si se confunden el día y el mes.
- **Ejemplos del PRD:** los de sus criterios de aceptación, tal cual.

**Qué no justifica un test:** subir la cobertura. Es un indicador; cada test se justifica
por el comportamiento que fija.

**Cómo se vigila:** la revisión adversarial mira los límites de cada regla nueva y los
prueba con mutantes.

## Opciones descartadas

- **Probar todos los casos desde la interfaz:** tests más lentos, y un fallo no señala la
  regla.
- **Generar los valores con una herramienta (Hypothesis):** una dependencia más, y los
  ejemplos se leen peor. Se puede reconsiderar para los cálculos de E2.

## Consecuencias

- **Buenas:** un criterio común para quien implementa y quien revisa; los fallos en un
  límite salen en tests rápidos.
- **Malas:** más casos por regla; nada automático comprueba que no falte un límite.

## Qué haría cambiar la decisión

Que se escape un fallo en un cálculo a pesar de probar sus límites: entonces se evalúa
generar los valores.
