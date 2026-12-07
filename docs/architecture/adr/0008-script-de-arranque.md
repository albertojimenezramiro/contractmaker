# ADR-0008 · Script de arranque: directorios, usuario y zona horaria

**Fecha:** 02/12/2026 · **Estado:** Reemplazado por ADR-0015 · **Decisión:** D-6 · **Nivel:** Transversal

## Contexto

Hay que decidir cómo toma el contenedor lo que necesita del equipo al arrancar. La
revisión adversarial del 28/11/2026 (H-3 de [los hallazgos](../hallazgos-decisiones.md))
amplió la decisión de «directorios» a «qué toma el contenedor del equipo»: la imagen
corre en UTC y como root, así que un PDF generado de madrugada saldría con la fecha del
día anterior y los ficheros escritos quedarían de root.

Lo que pide el PRD: RNF-11, un ordenador limpio con Linux y Docker, siguiendo solo el
README, en 15 minutos o menos, y la forma documentada guarda los datos y los PDF en
directorios del equipo; RNF-7, arrancar sin directorio de datos es un modo de
demostración en el que se acepta perder los datos; RF-33, sin configurar nada se usan
los datos y la firma de ejemplo, y los reales van en ficheros propios, fuera del
repositorio; PA-1, puede haber un script que haga toda la secuencia, de la forma más
sencilla posible; RF-29 y RF-2, la fecha del contrato y el año del número son los del
día de la generación y de la creación.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-4 — Docker en local, en marcha en 15 minutos o menos y sin pasos manuales; F-5 — que
se pueda probar bien; F-7 — datos, PDF y configuración en directorios del equipo; F-13 —
castellano, con formatos españoles.
Decisiones previas que limitan: ADR-0001 — imagen Docker construida desde el
repositorio; ADR-0006 — la base de datos es un fichero en el directorio de datos;
ADR-0007 — el puerto se publica solo en `127.0.0.1`, sin imponer versión de Docker.
Condiciones que debe respetar: D-6 — directorios montados locales, no de red; D-8 —
configuración en ficheros de texto editados fuera de la herramienta; D-10 y D-12 — que
sigan abiertas.

## Opciones consideradas

### A. Un script de arranque en el repositorio

Construye la imagen y la arranca con todo lo que toma del equipo.

- **A favor:** F-4, un solo comando, que funciona con el Docker de cualquier
  distribución; F-7, crea los directorios antes de montarlos, así que no quedan de root;
  F-1, unas 20 líneas de shell.
- **En contra:** F-1, un fichero más que mantener junto al README.

### B. Un fichero de Docker Compose

- **A favor:** F-1, declarativo; F-2, encaja si algún día hay más contenedores.
- **En contra:** F-4, el `docker compose` actual (`docker-compose-plugin`) se instala
  desde el repositorio de Docker o a mano; en Debian 12 la distribución solo trae
  `docker-compose` 1.29.2, la versión antigua con otro comando. Además, Compose no
  conoce por sí solo el usuario y el grupo del equipo.

### C. Un `docker run` largo escrito en el README

- **A favor:** F-1, nada que mantener salvo el README.
- **En contra:** F-4, copiar a mano un comando con 6 a 8 opciones, fácil de equivocar;
  F-7, si no se crean antes, los directorios quedan de root.

## Decisión

A: un script de arranque en el repositorio. El motivo principal es F-4 sin perder F-1:
un solo comando que funciona con el Docker de cualquier distribución y concentra en un
sitio todo lo que el contenedor toma del equipo.

Lo que hace el script:

- **Construye la imagen** y la arranca.
- **Directorios:** por defecto, `datos/` y `salida/` junto al script, dentro del clon del
  repositorio e ignorados por git. Se pueden cambiar con variables de entorno o
  argumentos, por ejemplo para guardar los datos reales fuera del clon. Los crea antes de
  arrancar, si no existen.
- **Configuración propia (RF-33):** opcional, indicando un directorio que se monta en
  solo lectura. Si no se indica, la aplicación usa los datos y la firma de ejemplo que
  trae la imagen. El formato de los ficheros lo decide D-8.
- **Usuario:** arranca el contenedor con el usuario y el grupo de quien ejecuta el script
  (`--user $(id -u):$(id -g)`), así que la base de datos y los PDF quedan como suyos.
- **Puerto:** solo en `127.0.0.1` (ADR-0007).

Además:

- **Zona horaria fija en la imagen:** `TZ=Europe/Madrid`. Las fechas son las de un
  negocio español: el contrato y su número llevan la fecha de España aunque se arranque
  en un equipo con otra zona horaria, y es igual en todos los equipos y en los tests.
  Heredar la del equipo dependería de cómo la configura cada distribución.
  `[SUPUESTO]` El diseñador trabaja con la hora de la España peninsular; si no, se cambia
  esa línea.
- **Modo de demostración (RNF-7):** si la aplicación arranca sin directorio de datos, por
  ejemplo con un `docker run` a mano, usa una base de datos dentro del contenedor y avisa
  de que los datos no se conservan.

Compose sería la opción correcta si hubiera varios contenedores, o si se exigiera el
Docker oficial por otro motivo. El `docker run` del README lo sería si el script diera
problemas de portabilidad; el README puede incluirlo como referencia.

## Consecuencias

- **Buenas:** se arranca con un comando y el Docker de la distribución; la base de datos
  y los PDF quedan del usuario del equipo; las fechas no dependen de la zona horaria del
  equipo; sin configurar nada, funciona con los datos de ejemplo (RF-33).
- **Malas:**
  - por defecto los datos y los PDF quedan dentro del clon del repositorio; los protege
    el `.gitignore`, y quien quiera tenerlos fuera lo indica al arrancar;
  - con un usuario arbitrario, la aplicación no puede escribir en el directorio de la
    imagen: cualquier cosa que necesite escribir tiene que ir a un directorio montado o
    temporal;
  - un equipo que trabaje en otra zona horaria vería las fechas de España.
- **Sobre las decisiones aplazadas:**
  - D-8: queda abierta; su condición se precisa: la configuración propia se lee de un
    directorio montado en solo lectura y, si no se indica, de los ejemplos de la imagen.
  - D-10 y D-12: quedan abiertas; los tests corren en el contenedor y no necesitan el
    script.
  - D-7: el script cumple su condición.

## Qué haría cambiar la decisión

Que la prueba de RNF-11, siguiendo solo el README en un equipo limpio, supere los 15
minutos por culpa del arranque; que aparezca un segundo contenedor (se pasa a Compose);
que los ficheros escritos queden de otro usuario; o que un PDF generado entre las 00:00
y las 02:00, hora de España, salga con otra fecha.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Montar con `--volume` un directorio que no existe hace que Docker lo cree en el equipo | https://docs.docker.com/engine/storage/bind-mounts/ | 02/12/2026 |
| `docker run --user <uid>:<gid>` fija el usuario y el grupo del proceso | https://docs.docker.com/reference/cli/docker/container/run/ | 02/12/2026 |
| El `docker compose` actual se instala desde el repositorio de Docker o a mano; en Debian 12 la distribución trae `docker-compose` 1.29.2 | https://docs.docker.com/compose/install/linux/, `apt-cache policy` en Debian 12 | 02/12/2026 |
| La imagen `python:3.14-slim` trae `tzdata`; sin `TZ` va en UTC; con `TZ=Europe/Madrid`, `date` y `datetime.now()` dan la hora de Madrid | ejecución en la imagen | 02/12/2026 |
| Con `--user $(id -u):$(id -g)` y directorios montados, la prueba de concepto de D-4 arrancó, guardó y generó el PDF | prueba de concepto, rama `poc/d4-nicegui` | 27/11/2026 |

- **No comprobado:** que un directorio creado por Docker al montarlo quede de root (se
  deduce de que lo crea el demonio; el script lo evita creándolo antes). En la iteración
  0 se comprueba que NiceGUI funciona con un usuario sin permisos sobre el directorio de
  la aplicación, que la base de datos y los PDF quedan del usuario del equipo y que un
  PDF generado de madrugada lleva la fecha de España.
