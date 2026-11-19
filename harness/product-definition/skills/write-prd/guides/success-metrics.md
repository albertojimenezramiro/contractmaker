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
