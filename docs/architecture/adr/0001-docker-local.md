# ADR-0001 · Imagen Docker local, sin servicios externos

**Fecha:** 27/11/2026 · **Estado:** Aceptado · **Decisión:** D-1 · **Nivel:** Fundacional

## Contexto

Viene impuesta por la restricción del PRD «Ejecución en local, sin servicios externos,
con Docker» (sección 9) y por PA-1, resuelto el 19/11/2026: la herramienta se ejecuta en
el ordenador personal Linux, empaquetada en una imagen Docker que se construye desde el
propio repositorio. El origen es el diseñador, para que los evaluadores del máster la
puedan arrancar en su máquina sin depender de servidores (RNF-11).

## Decisión

La herramienta se empaqueta en una imagen Docker que se construye desde el repositorio
y se ejecuta en local, sin ningún servicio externo. Construir la imagen y arrancarla
basta para tenerla funcionando en un Linux limpio con Docker, siguiendo solo el README.
Los datos, los PDF generados y la configuración propia del diseñador quedan en
directorios del equipo (cómo se indican lo decide D-6).

## Qué haría cambiar la decisión

Que el diseñador retire la restricción, por ejemplo porque la herramienta deje de tener
que arrancarse en máquinas ajenas o pase a servirse desde un servidor. Se sabría por un
cambio en la sección 9 o en PA-1 del PRD.
