# Guía: Jobs-to-be-done

Un job describe el progreso que busca la persona. Es anterior al producto: no habla
de él, ni de umbrales, ni de cómo se implementa. Es una hipótesis de demanda.

Sirven después para resolver requisitos ambiguos o que faltan: apuntan a la
interpretación que le sirve a quien tiene el problema.

## Formato

Job stories, con la situación primero y sin rol de persona:

```
### JTBD-<n> — <Progreso que busca, en pocas palabras>

- **Cuando:** <disparador concreto>
- **Quiero:** <progreso>
- **Para:** <resultado que persigue>
- **Hoy se resuelve:** <alternativa actual>
- **Coste:** <qué le cuesta hoy>
```

Cada job responde a:

- ¿En qué situación aparece la necesidad? El disparador.
- ¿Qué progreso busca la persona en ese momento?
- ¿Cómo lo resuelve hoy y qué le cuesta?
- ¿Tiene una dimensión además de la funcional (emocional, social)? Si es relevante,
  menciónala en «Para».

Cuando ayude, escribe **anti-jobs** (`AJ-n`): los jobs de los no-usuarios, en el mismo
formato. Dan criterio para rechazar funcionalidades.

## Ejemplos

De un producto de coordinación de equipos pequeños:

```
### JTBD-1 — Saber en qué anda el equipo sin molestar

- **Cuando:** llego por la mañana o vuelvo de una reunión larga.
- **Quiero:** saber en qué anda el equipo.
- **Para:** decidir por dónde sigo sin interrumpir ni esperar a nadie.
- **Hoy se resuelve:** preguntando por chat y esperando, alargando la reunión diaria
  o mirando el gestor de tareas.
- **Coste:** tiempo de espera hasta tener respuesta.

### JTBD-2 — No empezar algo que otra persona ya está tocando

- **Cuando:** voy a empezar una tarea ya elegida.
- **Quiero:** saber si alguien trabaja ya en eso.
- **Para:** no hacerlo dos veces.
- **Hoy se resuelve:** preguntando por chat, mirando el gestor o empezando sin
  preguntar.
- **Coste:** tiempo perdido haciendo algo que ya hacía otra persona.
```

## Comprobaciones

Pásalas a cada job antes de presentarlo:

- **¿Funciona sin la solución?** Quita todo lo que tenga que ver con el producto: se
  tiene que seguir entendiendo. Sin palabras de solución («lista», «pantalla»,
  «notificación»).
- **¿Tiene un disparador concreto?** Sin momento no hay escenario, y sin escenario no
  hay prueba. Un job sin disparador justifica cualquier funcionalidad.
- **¿Hay alternativa actual?** Si nadie lo resuelve hoy de ninguna forma, quizá no hay
  demanda. Y sin alternativa no hay «antes» para las métricas.
- **¿Progreso o funcionalidad?** ¿Alguien buscaría eso por sí mismo, o es un medio
  para otra cosa? Detecta requisitos o costes disfrazados de job.

Y al conjunto, cuando ya existan los requisitos y las métricas:

- **¿Cada job sostiene requisitos y cada requisito sirve a algún job?** Se comprueba
  en la revisión de conjunto con la matriz de traza.
