# Guía: Requisitos funcionales

Dicen qué debe hacer el sistema a nivel de producto, no de endpoint ni de pantalla
concreta. Cada uno tiene que poder verificarse con una prueba o una métrica.

## De dónde salen

Los jobs describen el progreso sin solución; la propuesta de valor y el alcance ya
eligieron la solución. Un requisito sale de aplicar esa solución al job. Nunca es una
copia del job.

Empieza por los candidatos del alcance: para cada uno, qué reglas, acciones o
capacidades necesita el sistema para que funcione, sin que entre nada del no-alcance.
Después, afina con estos cuatro recorridos. Cada uno saca requisitos que los otros no
sacan:

1. **Los jobs con la solución.** Recorre cada job desde su disparador hasta su
   resultado con la solución elegida. En cada paso, qué debe hacer el sistema para
   avanzar.
2. **Los principios y exclusiones.** De aquí salen los requisitos negativos («el
   sistema no debe…»). No salen de los jobs.
3. **El ciclo de vida de cada entidad.** Para cada concepto del dominio: si se puede
   crear, ver, cambiar y borrar, y qué transiciones de estado admite.
4. **Cada superficie con todos sus estados.** Para cada sitio donde la persona
   interactúa con el sistema: qué pasa vacío, cargando, con error, sin conexión, o
   cuando dos personas tocan lo mismo a la vez. Pueden salir también no funcionales.

## Estructura

```
### RF-<n> — <Comportamiento, no beneficio>

<El sistema debe… Una sola capacidad.>

- **Aceptación:** <comprobación observable desde fuera, que pueda fallar.>
- **Traza:** <Sirve a: JTBD-n / Habilitador de RF-n / Principio: <nombre>.>
- **Motivo:** <opcional; por qué existe.>
```

- Id estable `RF-n`; no se renumera.
- El título dice el comportamiento, no el beneficio.
- El enunciado tiene al sistema como sujeto y una sola capacidad: «El sistema debe
  permitir…», «La lista debe mostrar…».
- La traza solo admite tres formas: `Sirve a: JTBD-n`, `Habilitador de RF-n` o
  `Principio: <nombre>`. Se pueden combinar, pero sin texto añadido: cualquier
  justificación va en «Motivo».
- Supuestos marcados `[SUPUESTO]`. Si depende de un punto abierto, cita su `PA-n`.

Ejemplo:

```
### RF-17 — Cada fila muestra título, responsable y estado

La lista debe mostrar en cada tarea su título, el nombre de su responsable y su
estado, sin necesidad de abrirla.

- **Aceptación:** en una lista con al menos una tarea en cada estado, los tres datos
  de cada tarea se leen sin ninguna interacción; el responsable aparece por su nombre,
  nunca por su email ni por un identificador.
- **Traza:** Sirve a: JTBD-1, JTBD-2, JTBD-3.
- **Motivo:** es lo que permite responder «quién está en qué» sin preguntar. Que eso
  se consiga con 200 tareas lo mide RNF-3 y depende de PA-3.
```

## Comprobaciones

Pásalas a cada requisito antes de presentarlo:

- **¿El criterio comprueba el sistema, no el job?** Si el sistema puede cumplir el
  enunciado y aun así fallar el criterio (o al revés), el criterio está mal.
- **¿Hay adjetivos en vez de umbrales?** «Rápido», «grande», «sin espera» no se pueden
  fallar. Sustitúyelos por un número o un criterio observable; si aún no se puede
  decidir, pon el número marcado `[SUPUESTO]`.
- **¿Hay un solo comportamiento?** Si dos partes se pueden aceptar o rechazar por
  separado, son dos requisitos.
- **¿El motivo está fuera del enunciado?** El enunciado y el criterio tienen que ser
  limpios. Cualquier explicación va en «Motivo»: si se mezcla, un agente puede leerla
  como parte del requisito.
- **¿Da por hecha una superficie?** Si dice «al abrir una tarea», otro requisito tiene
  que garantizar que se puede abrir.
- **¿Usa conceptos sin definir?** Los sustantivos del dominio («responsable», «libre»,
  «vencida») tienen que estar en el glosario. Si no, anótalos para él.
- **¿Choca con el no-alcance?** Si el requisito necesita algo excluido, hay una
  tensión que resolver con la persona.
- **¿Falta algún requisito negativo?** Si una exclusión no es evidente o alguien la
  daría por incluida, necesita un «el sistema no debe…».
- **¿Es huérfano?** Si no sirve a un job, no habilita otro requisito y no sale de un
  principio, o sobra o falta un job. Una traza a otra cosa (un supuesto, una sección,
  una regla del alcance) no cuenta: el requisito sigue siendo huérfano.
- **¿La traza lleva justificaciones?** Si hay texto entre paréntesis o explicaciones
  junto a los ids, muévelo a «Motivo».
