# Guía: Problema y contexto, y Usuarios

## 1. Problema y contexto

Se escribe como si aún no se supiera qué solución se va a construir. Quien lo lea
debe poder responder:

- Cuál es el problema, quién lo tiene y en qué situación, sin rastro del producto.
- Qué ocurre hoy, con al menos un caso concreto.
- Qué coste tiene, con cifra y fuente, o diciendo que no se ha medido.
- Cómo se resuelve ahora y por qué no basta.
- Por qué merece atención ahora.
- Qué parte del problema no se va a resolver.
- De qué contexto parte el proyecto: qué existe ya.

### Comprobaciones

- **¿Se cuela la solución?** Si aparece el producto o una funcionalidad («falta una
  lista compartida»), reescríbelo como el problema que esa solución resolvería.
- **¿Síntomas separados del coste?** El síntoma es lo que se ve («se pregunta mucho
  por chat»); el coste es lo que se pierde («tiempo esperando respuesta»). Van en
  campos distintos.
- **¿Hechos separados de creencias?** Cada afirmación que no venga de una fuente se
  marca `[SUPUESTO]`. El campo «Evidencia» dice de dónde sale cada cosa.
- **¿Cifras inventadas?** Ninguna. Sin dato, «sin medir».

## 2. Usuarios

Se definen por situaciones y comportamientos, no por datos demográficos. Hay que:

- elegir **un** usuario primario;
- acotar el segmento lo suficiente para que el MVP pueda servirle bien;
- describir el contexto de uso: momento, frecuencia, dispositivo, nivel técnico;
- definir los no-usuarios y por qué se quedan fuera;
- decidir quién gana si los intereses de dos tipos de usuario chocan.

### Comprobaciones

- **¿Hay un solo usuario primario?** Si hay dos «igual de importantes», pide a la
  persona que elija. El MVP no puede optimizar para los dos.
- **¿El segmento está acotado?** «Equipos» no lo está; «equipos remotos de 3 a 10
  personas que ya usan un chat» sí.
- **¿Los no-usuarios tienen motivo?** Cada uno con el suyo. Son los que más
  funcionalidades permiten rechazar después.
- **¿Coincide con el borrador?** Si cambia el usuario o los no-usuarios respecto al
  borrador de alcance, dilo y anótalo para el apéndice de diferencias.
