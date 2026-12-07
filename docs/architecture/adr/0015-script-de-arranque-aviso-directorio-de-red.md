# ADR-0015 · Script de arranque: directorios, usuario, zona horaria y aviso si los datos están en red

**Fecha:** 07/12/2026 · **Estado:** Aceptado · **Decisión:** D-6 · **Nivel:** Transversal
· **Reemplaza a:** ADR-0008

## Contexto

Hay que decidir cómo toma el contenedor lo que necesita del equipo al arrancar:
directorios, usuario y zona horaria. ADR-0008 lo decidió con un script de arranque. La
revisión adversarial del 07/12/2026 encontró un hueco (H-15 de
[los hallazgos](../hallazgos-decisiones.md)): la condición del mapa exige directorios
«locales y no de red», ADR-0014 recuerda que SQLite no es fiable sobre sistemas de
ficheros de red, y ADR-0008 permite mover el directorio de datos «fuera del clon» sin
decir cómo se respeta esa condición. Un directorio de datos en red o en una carpeta
sincronizada puede corromper la base de datos y perder la durabilidad de RNF-7.

Este ADR repite la decisión de ADR-0008 y añade cómo se respeta la condición.

El riesgo es solo del directorio de datos, donde está la base de datos: los PDF de
salida no corren peligro en una carpeta de red, y la configuración es de solo lectura.
Hay dos casos: los sistemas de ficheros de red (NFS, SMB/CIFS, SSHFS, una carpeta
compartida montada desde el gestor de archivos), que se pueden detectar, y las carpetas
sincronizadas (Dropbox, OneDrive, Syncthing), que están en el disco local y no se pueden
distinguir.

Lo que pide el PRD: RNF-11, un ordenador limpio con Linux y Docker, siguiendo solo el
README, en 15 minutos o menos, y la forma documentada guarda los datos y los PDF en
directorios del equipo; RNF-7, 0 cambios confirmados perdidos, y arrancar sin directorio
de datos es un modo de demostración en el que se acepta perderlos; RF-33, sin configurar
nada se usan los datos y la firma de ejemplo, y los reales van en ficheros propios,
fuera del repositorio; PA-1, puede haber un script que haga toda la secuencia; RF-29 y
RF-2, la fecha del contrato y el año del número son los del día de la generación y de la
creación.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-4 — Docker en local, en marcha en 15 minutos o menos y sin pasos manuales; F-5 — que
se pueda probar bien; F-7 — datos, PDF y configuración en directorios del equipo; F-10 —
no perder nada confirmado; F-13 — castellano, con formatos españoles.
Decisiones previas que limitan: ADR-0001 — imagen Docker construida desde el
repositorio; ADR-0009 — configuración en TOML, en un directorio propio en solo lectura o
los ejemplos de la imagen; ADR-0013 — el puerto se publica solo en `127.0.0.1`, sin
imponer versión de Docker; ADR-0014 — la base de datos es un fichero en el directorio de
datos, que tiene que estar en un sistema de ficheros local.
Condiciones que debe respetar: D-6 — directorios montados locales, no de red; D-11 — que
siga abierta.

## Opciones consideradas

### Cómo se arranca (las de ADR-0008)

- **Un script de arranque en el repositorio.** A favor: F-4, un solo comando, que
  funciona con el Docker de cualquier distribución; F-7, crea los directorios antes de
  montarlos; F-1, unas 20 líneas de shell. En contra: un fichero más que mantener junto
  al README.
- **Docker Compose.** A favor: declarativo. En contra: F-4, el `docker compose` actual se
  instala desde el repositorio de Docker o a mano (Debian 12 solo trae `docker-compose`
  1.29.2), y no conoce por sí solo el usuario del equipo.
- **Un `docker run` largo en el README.** A favor: nada que mantener. En contra: F-4, un
  comando con 6 a 8 opciones, fácil de equivocar; F-7, los directorios quedan de root si
  no se crean antes.

### Cómo se respeta que los datos sean locales (nuevo, H-15)

#### A. Solo una advertencia en el README

- **A favor:** F-1, nada de código.
- **En contra:** F-10, quien no la lea no se entera.

#### B. A, más un aviso del script si el directorio de datos está en red o en FUSE

- **A favor:** F-10, el aviso aparece justo cuando hace falta; F-4, no bloquea; F-1,
  unas 5 líneas.
- **En contra:** no detecta las carpetas sincronizadas; `fuse.*` puede avisar de más con
  un cifrado local por FUSE.

#### C. A, más que el script se niegue a arrancar

- **A favor:** F-10, imposible equivocarse.
- **En contra:** F-4, un falso positivo impide usar la herramienta sin motivo, y hace
  falta una forma de saltarse la comprobación.

## Decisión

Un script de arranque en el repositorio, como en ADR-0008, que además avisa si el
directorio de datos está en red (B). El motivo principal es F-4 sin perder F-1, como en
ADR-0008, y para H-15 F-10: el aviso llega en el momento justo, cuesta unas pocas líneas
y nunca impide arrancar.

Lo que hace el script:

- **Construye la imagen** y la arranca.
- **Directorios:** por defecto, `datos/` y `salida/` junto al script, dentro del clon del
  repositorio e ignorados por git. Se pueden cambiar con variables de entorno o
  argumentos, por ejemplo para guardar los datos reales fuera del clon. Los crea antes de
  arrancar, si no existen.
- **Aviso si los datos están en red (H-15):** mira el tipo del sistema de ficheros del
  directorio de datos con `findmnt -n -o FSTYPE -T`. Si es `nfs*`, `cifs`, `smb*` o
  `fuse.*`, muestra un aviso claro de que la base de datos puede corromperse y perder
  cambios, y arranca igualmente. Si `findmnt` no está, se salta la comprobación.
- **Configuración propia (RF-33):** opcional, indicando un directorio que se monta en
  solo lectura; si no se indica, se usan los ejemplos de la imagen (ADR-0009).
- **Usuario:** arranca el contenedor con el usuario y el grupo de quien ejecuta el script
  (`--user $(id -u):$(id -g)`), así que la base de datos y los PDF quedan como suyos.
- **Puerto:** solo en `127.0.0.1` (ADR-0013).

Además:

- **README:** junto a la opción de cambiar el directorio de datos, advierte que tiene
  que estar en un disco local, ni en red ni en una carpeta sincronizada (Dropbox,
  OneDrive, Syncthing), que el script no puede detectar.
- **Zona horaria fija en la imagen:** `TZ=Europe/Madrid`. El contrato y su número llevan
  la fecha de España aunque se arranque en un equipo con otra zona horaria, y es igual en
  todos los equipos y en los tests. `[SUPUESTO]` El diseñador trabaja con la hora de la
  España peninsular; si no, se cambia esa línea.
- **Modo de demostración (RNF-7):** si la aplicación arranca sin directorio de datos, por
  ejemplo con un `docker run` a mano, usa una base de datos dentro del contenedor y avisa
  de que los datos no se conservan.

Compose sería la opción correcta si hubiera varios contenedores. Negarse a arrancar con
los datos en red (C) lo sería si los datos fueran reales y valiosos; con datos simulados
en el MVP (PA-6), basta el aviso.

## Consecuencias

- **Buenas:** se arranca con un comando y el Docker de la distribución; la base de datos
  y los PDF quedan del usuario del equipo; las fechas no dependen de la zona horaria del
  equipo; sin configurar nada funciona con los datos de ejemplo; quien apunte los datos a
  una carpeta de red lo sabe al arrancar.
- **Malas:**
  - por defecto los datos y los PDF quedan dentro del clon del repositorio; los protege
    el `.gitignore`;
  - con un usuario arbitrario, la aplicación no puede escribir en el directorio de la
    imagen: lo que necesite escribir va a un directorio montado o temporal;
  - un equipo que trabaje en otra zona horaria vería las fechas de España;
  - las carpetas sincronizadas no se detectan; solo las advierte el README;
  - `fuse.*` avisa también con un cifrado local por FUSE.
- **Sobre las decisiones aplazadas:**
  - D-11: queda abierta; no le afecta.

## Qué haría cambiar la decisión

Que la prueba de RNF-11, siguiendo solo el README en un equipo limpio, supere los 15
minutos por culpa del arranque; que aparezca un segundo contenedor (se pasa a Compose);
que los ficheros escritos queden de otro usuario; que un PDF generado entre las 00:00 y
las 02:00, hora de España, salga con otra fecha; o que en la medición se pierdan o se
corrompan encargos con el directorio de datos en red o sincronizado a pesar del aviso
(se pasa a negarse a arrancar).

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Montar con `--volume` un directorio que no existe hace que Docker lo cree en el equipo | https://docs.docker.com/engine/storage/bind-mounts/ | 02/12/2026 |
| `docker run --user <uid>:<gid>` fija el usuario y el grupo del proceso | https://docs.docker.com/reference/cli/docker/container/run/ | 02/12/2026 |
| El `docker compose` actual se instala desde el repositorio de Docker o a mano; en Debian 12 la distribución trae `docker-compose` 1.29.2 | https://docs.docker.com/compose/install/linux/, `apt-cache policy` en Debian 12 | 02/12/2026 |
| La imagen `python:3.14-slim` trae `tzdata`; con `TZ=Europe/Madrid`, `date` y `datetime.now()` dan la hora de Madrid | ejecución en la imagen | 02/12/2026 |
| Con `--user $(id -u):$(id -g)` y directorios montados, la prueba de concepto de D-4 arrancó, guardó y generó el PDF | prueba de concepto, rama `poc/d4-nicegui` | 27/11/2026 |
| El bloqueo de ficheros en sistemas de ficheros de red no es fiable para SQLite | https://www.sqlite.org/faq.html | 28/11/2026 |
| `findmnt -n -o FSTYPE -T <dir>` (util-linux 2.38.1) da `ext4` para un disco local y `fuse.gvfsd-fuse` para una carpeta de red montada desde el gestor de archivos; `stat -f` solo da `ext2/ext3` o un `fuse` genérico | ejecución en Debian 12 | 07/12/2026 |

- **No comprobado:** el tipo que da `findmnt` con NFS, SMB y SSHFS reales (se espera
  `nfs`/`nfs4`, `cifs`/`smb3` y `fuse.sshfs`); que un directorio creado por Docker al
  montarlo quede de root. En la iteración 0 se comprueba que NiceGUI funciona con un
  usuario sin permisos sobre el directorio de la aplicación, que la base de datos y los
  PDF quedan del usuario del equipo y que un PDF generado de madrugada lleva la fecha de
  España.
