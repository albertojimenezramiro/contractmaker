# Guía: Requisitos no funcionales

Un requisito funcional describe qué hace el sistema: es una capacidad que existe o no.
Un no funcional describe cómo de bien lo hace: es una cualidad medida en una escala
(rapidez, capacidad, frescura, accesibilidad, resistencia a fallos, seguridad).

**Prueba para distinguirlos:** si al quitar el requisito el sistema deja de hacer algo,
es funcional. Si hace lo mismo pero peor, es no funcional.

Muchas veces van en pareja: un RF con la capacidad y un RNF con la cualidad exigida. Si
un requisito mezcla las dos cosas, sepáralo en dos.

## Frontera con las métricas de éxito

Un RNF y una métrica pueden hablar de la misma cantidad (un tiempo, por ejemplo) y aun
así ser cosas distintas:

| | RNF | Métrica de éxito |
|---|---|---|
| Qué dice | Qué es capaz de permitir el producto | Si el usuario consigue el progreso del job |
| Cuándo y cómo | Antes de dar algo por terminado, en una prueba con condiciones preparadas | Después del lanzamiento, en uso real |
| Contra qué | Un umbral fijo | Una línea base de antes del producto |
| Si falla | Se arregla el producto | Se replantea la apuesta |

Que intervenga el usuario no lo convierte en métrica: los RNF de usabilidad (cuánto
tarda una persona en completar una tarea, si la completa sin ayuda) incluyen al usuario
y son RNF, porque se miden en condiciones preparadas.

Tres preguntas para decidir:

1. ¿Se puede comprobar sin uso real, en una prueba preparada? Entonces es un RNF.
2. Si falla, ¿se arregla el producto o se replantea la apuesta? Lo primero es un RNF.
3. ¿Puede cumplirse a la perfección y el MVP fracasar igual? Un RNF tiene que poder;
   si cumplirlo equivale a que el MVP ha funcionado, es una métrica.

La relación entre ambos es de medio a fin: el RNF es condición para que la hipótesis de
la métrica pueda cumplirse, pero no la garantiza.

## Alcance de un RNF

- **Local:** afecta a una sola función. Puede quedarse como RNF o ir como criterio de
  aceptación del RF. Si se queda como RNF, el umbral se escribe una vez aquí y el RF lo
  referencia.
- **Transversal:** afecta a varias funciones o a todas. Se queda como RNF.

Los RNF también sirven a los jobs, a través de la calidad con que se cumplen. Pueden
salir de la definición de usuario (su dispositivo, su nivel técnico, su conexión) o de
un principio. Recorre las superficies y sus estados: de ahí salen muchos.

## Estructura

```
### RNF-<n> — <Cualidad, en pocas palabras>

- **Atributo:** <cualidad.>
- **Métrica:** <qué se mide.>
- **Umbral:** <número, nivel o cero que separa cumplir de no cumplir.>
- **Objetivo de diseño:** <opcional; valor deseable que orienta el diseño.>
- **Condición:** <en qué circunstancias se evalúa.>
- **Cómo se mide:** <breve.>
- **Aplica a:** <RF-n, o «todos».>
- **Motivo:** <opcional; por qué ese umbral.>
```

### Umbral y objetivo de diseño

- **El umbral decide la aceptación.** Es la única línea entre cumplir y no cumplir.
- **El objetivo de diseño orienta las decisiones técnicas.** Al elegir entre
  alternativas, se prefiere la que más se acerque a él. Nunca sirve para rechazar: un
  resultado entre el umbral y el objetivo cumple el requisito.
- **Úsalo solo cuando haga falta:** cuando hay un valor deseable claramente mejor que el
  mínimo y aún no se sabe si es alcanzable técnicamente. Si no, basta con el umbral.

Ejemplo: «Umbral: 30 segundos o menos. Objetivo de diseño: 15 segundos o menos». Se
diseña persiguiendo 15; si se consiguen 22, se acepta.

El umbral lleva solo el valor. Lo que explica por qué ese valor va en «Motivo», fuera
del requisito: si se mezcla, un agente puede leerlo como parte de lo que hay que
cumplir. Y si lo que aparece es cómo conseguirlo («con una copia diaria», «con una
caché»), eso es diseño: no va en el RNF, sino como punto abierto para el diseño técnico.

Ejemplos:

```
### RNF-1 — Capacidad en la apertura de reservas

- **Atributo:** capacidad.
- **Métrica:** porcentaje de intentos de reserva que terminan sin error.
- **Umbral:** al menos el 99 %.
- **Condición:** 200 socios reservando en los 5 minutos posteriores a la apertura.
- **Cómo se mide:** prueba de carga que simula esos 200 socios.

### RNF-2 — Frescura

- **Atributo:** frescura de la información.
- **Métrica:** tiempo desde que se guarda un cambio hasta que aparece en la vista
  abierta de otra persona.
- **Umbral:** menos de 5 segundos en el 95 % de los cambios [SUPUESTO].
- **Condición:** 10 personas conectadas, 200 tareas y conexión normal.
- **Cómo se mide:** con dos sesiones abiertas, 20 cambios en una, midiendo cuánto
  tardan en verse en la otra.
```

## Comprobaciones

- **¿Es de verdad no funcional?** Aplica la prueba de quitarlo.
- **¿Tiene umbral numérico o binario?** Sin umbral no se puede fallar. Si no se sabe,
  pon un valor razonable marcado `[SUPUESTO]` y abre un `PA-n`.
- **¿El umbral es solo el valor?** Si lleva justificaciones o implicaciones («implica
  una copia de seguridad…»), sepáralas: el porqué va a «Motivo» y el cómo, a un punto
  abierto.
- **¿Hay un solo umbral?** Si aparecen dos valores («objetivo» y «mínimo aceptable»),
  el que decide la aceptación es el umbral y el otro, si se quiere perseguir, es el
  objetivo de diseño. Que no quede duda de cuál es cuál.
- **¿Tiene condición?** Un umbral sin condiciones (cuántos usuarios, cuántos datos,
  qué conexión) no se puede reproducir.
- **¿Se puede medir?** «Cómo se mide» tiene que ser algo que alguien pueda hacer.
- **¿Está a nivel de producto?** Habla de lo que percibe el usuario o de lo que debe
  soportar el producto, no de cómo se consigue (sin cachés, réplicas ni tecnologías).
