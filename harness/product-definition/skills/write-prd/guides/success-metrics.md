# Guía: Métricas de éxito

Una métrica de éxito es una señal observable y medible, definida antes de construir,
que decide si la apuesta del MVP ha funcionado. Mide si el usuario consiguió el
progreso de un job gracias al MVP. No mide el uso de una funcionalidad.

## Cómo crearlas

1. **Escribe la hipótesis a partir del job:** qué haría distinto el usuario si el job
   estuviera resuelto. Se mide ese comportamiento, que tiene que existir ya hoy (cuánto
   se pregunta, cuánto se tarda, cuántas veces no aparece algo), para poder compararlo
   antes y después.
2. **Defínela entera:**
   - **Mide:** el `JTBD-n` del que sale.
   - **Definición:** qué se cuenta exactamente, por persona y periodo.
   - **Población:** sobre quién se mide.
   - **Ventana temporal:** cuándo.
   - **Línea base:** el valor antes del producto, como referencia. Si no se tiene, cómo
     y cuándo se obtendrá.
   - **Umbral objetivo:** el valor que confirma la hipótesis.
   - **Umbral de abandono:** el valor que la descarta.
   - **Fuente:** de dónde sale el dato. Revela si hace falta trabajo extra para medir.
   - **Responsable y fecha de revisión:** una persona concreta y la fecha en que se
     compara con los umbrales.
3. **Comprueba que se podrá medir:** qué hay que preparar, a quién hay que pedir
   permiso.
4. **Decide qué se hace si cae entre los dos umbrales.**

## Uso real, no banco de pruebas

Una métrica de éxito se mide en el uso real, después del lanzamiento, en las condiciones
en las que aparece el job: su disparador, su urgencia, el tiempo que pasa entre un uso y
el siguiente. Si la medida prepara las condiciones (casos conocidos, datos decididos de
antemano, el producto recién aprendido, nadie esperando), elimina justo el coste que el
producto promete quitar, y lo que mide es si el producto *es capaz*, no si el usuario
*consigue* el progreso. Eso es un requisito no funcional o un criterio de aceptación, y
se queda en su sección.

No se trata de experimento contra uso real: un piloto vale si reproduce las condiciones
del job. Lo que no vale es quitarlas.

**Si el suceso que se mide es poco frecuente** (pocas ofertas al año, una mudanza), no
lo sustituyas por una simulación. Alarga la ventana, acepta pocos casos y decide con
criterio además de con la cifra, o busca una señal del mismo job que ocurra más a
menudo. Dilo en «Se podrá medir»: que una métrica tarde en dar datos es una
restricción; que mida otra cosa es un error.

Ejemplo:

```
### M-1 — Las personas dejan de preguntarse por chat en qué está cada una

- **Mide:** JTBD-1
- **Definición:** mensajes que preguntan en qué está alguien o cómo va una tarea, por
  persona y semana.
- **Población:** las 6 personas del equipo que usa el producto.
- **Ventana temporal:** semanas 3 y 4 de uso.
- **Línea base:** 12 preguntas por persona y semana, medidas las 2 semanas antes del
  lanzamiento.
- **Umbral objetivo:** 4 o menos.
- **Umbral de abandono:** 9 o más.
- **Fuente:** exportación del chat del equipo.
- **Responsable y fecha de revisión:** <persona>, viernes de la semana 4.
- **Se podrá medir:** comprobar que el chat se puede exportar y que el equipo está de
  acuerdo; acordar ejemplos de preguntas que cuentan. Se cuenta sin identificar a la
  persona.
- **Si cae entre los umbrales:** se pregunta al equipo por qué sigue preguntando, se
  corrige la causa y se vuelve a medir unas semanas después.
```

## Comprobaciones

- **¿Mide un comportamiento, no el uso?** «Tareas creadas» o «usuarios activos» miden
  uso. La pregunta es qué dejó de pasar o empezó a pasar en la vida del usuario.
- **¿Se mide en las condiciones del job?** Confronta cada condición de la medida
  (población, ventana, datos, casos) con el disparador y el coste del job. Si alguna
  condición del job desaparece en la medida, se está midiendo otra cosa.
- **¿Qué se hace si cae entre los umbrales?** Si la respuesta es «se arregla el
  producto», es un requisito no funcional, no una métrica. Una métrica que falla pone en
  duda la apuesta.
- **¿Repite un RNF o un criterio de aceptación?** Si la misma cantidad, con un umbral
  parecido, se puede comprobar en una prueba antes de lanzar, ya es un RNF o la
  aceptación de un RF. La métrica tiene que decir algo que esas pruebas no pueden decir.
- **¿Sale de un job?** Cada métrica cita su `JTBD-n`, y los jobs principales de la
  propuesta de valor tienen al menos una.
- **¿Tiene línea base?** Sin «antes» no hay comparación. Si no existe, la primera
  tarea es obtenerla, y debe constar.
- **¿La línea base es 0 % porque la métrica depende del producto?** «Porcentaje de
  veces que el producto da la respuesta» vale 0 antes de que exista: eso mide uso, no
  progreso. Reformúlala con el comportamiento que ya existe hoy y que el producto
  debería cambiar («búsquedas que acaban revolviendo», «preguntas a otra persona»). Si
  hace falta un dato del producto, que sea una métrica de apoyo, no la que decide.
- **¿Los umbrales están decididos?** Ni inventados ni vagos. Si la persona no puede
  fijarlos aún, márcalos `[SUPUESTO]` y abre un `PA-n`.
- **¿Hay responsable y fecha?** Sin ellos nadie decide.
- **¿Cabe en el MVP?** Pocas métricas, las que deciden la apuesta. Una o dos por job
  principal.
