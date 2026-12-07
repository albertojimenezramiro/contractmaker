# Hallazgos de las decisiones de arquitectura

Hallazgos de las revisiones del mapa de decisiones (`decisions.md`) y de los ADR que
quedan pendientes de decidir. Se resuelven con `/arch-decisions:make-decision` sobre la
decisión afectada: si ya estaba decidida, con un ADR nuevo que reemplace al anterior. Al
aplicarlos se marcan como `[RESUELTO]`, con la decisión y la fecha.

## Revisión adversarial de la arquitectura 28/11/2026

Revisión hecha por el subagente `decisions-reviewer`, sin el contexto de la conversación
en la que se tomaron las decisiones. Se verificaron todas las citas, y las capacidades
técnicas en la imagen de la prueba de concepto de D-4 y en el sistema. No se descartó
ningún hallazgo. Van de más a menos severo.

### H-1 — Dos pestañas con el mismo encargo se pisan cambios y se saltan el bloqueo [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta.
- **Decisión afectada:** D-5 (y D-3).
- **Qué ocurre:** cada cambio guarda el encargo entero, y nada dice qué pasa si el mismo
  encargo está abierto en más de una sesión.
- **Evidencia:** ADR-0005, «cada cambio confirmado guarda el encargo entero en una sola
  transacción […], así que no hace falta seguir qué ha cambiado»; ADR-0003, «La lógica
  de la interfaz corre en el servidor»; RNF-7, «0 cambios confirmados perdidos»; RF-40,
  «En ese estado no se puede editar ni añadir nada, ni volver a generar el PDF». En
  NiceGUI cada pestaña construye su propia vista. En la prueba de concepto no ocurría
  porque las pestañas compartían el mismo objeto en memoria, pero eso no está escrito
  en ningún ADR.
- **Escenario de fallo:** el diseñador tiene el encargo abierto en las pestañas A y B.
  Cambia horas en B y después sale de un campo en A: A guarda su copia antigua entera y
  borra los cambios de B (RNF-7). Si B genera el PDF y bloquea el encargo, un guardado
  desde A edita un encargo bloqueado, que deja de coincidir con su PDF (RF-40).
- **Propuesta:** que D-5 fije una regla de concurrencia: un número de versión que se
  comprueba al guardar, o una sola sesión a la vez. Que el dominio rechace cambios en un
  encargo con «PDF generado», no solo la vista. Incluirlo en la prueba de la iteración 0.
- **Decisión (01/12/2026):** ADR-0006, que reemplaza a ADR-0005. Una sola instancia de
  cada encargo en el proceso, que comparten todas las pestañas, y el dominio rechaza los
  cambios en un encargo con «PDF generado». La versión optimista queda como disparador
  si dos procesos pudieran usar el mismo fichero.

### H-2 — Que solo se acceda desde el equipo depende de una versión de Docker que nada impone [RESUELTO]

- **Clasificación:** confirmado (la parte de Docker y de la prueba); dudoso (la parte del
  navegador). Severidad: alta.
- **Decisión afectada:** D-7 y D-2.
- **Qué ocurre:** RNF-8 se apoya solo en publicar el puerto en `127.0.0.1`, que exige
  Docker 28.0.0 o posterior; la condición solo se avisa en el README y no se ha probado
  como pide el PRD.
- **Evidencia:**
  - ADR-0002, «exige Docker 28.0.0 o posterior, que el README tendrá que indicar» y «En
    versiones anteriores a la 28.0.0, equipos del mismo segmento de red pueden llegar a
    puertos publicados en `127.0.0.1`»;
  - ADR-0002, «hay un puerto local abierto […] accesible para cualquier proceso del
    propio equipo»;
  - ADR-0004, POC 1, «Desde la IP de red del equipo no responde», frente a RNF-8, «intentar
    abrirla desde otro equipo de la misma red»;
  - comprobado (28/11/2026): en Debian 12 el paquete `docker.io` de la distribución es la
    versión 20.10.24, anterior a la 28;
  - comprobado (28/11/2026): NiceGUI 4.1.0 crea su servidor de socket.io con
    `cors_allowed_origins='*'` (`nicegui/nicegui.py`, línea 53), así que no filtra el
    origen de las conexiones;
  - el mapa tiene D-7 como «Pendiente», pero el C4 ya dibuja «HTTP, solo 127.0.0.1».
- **Escenario de fallo:** un evaluador instala el Docker de su distribución, pasa por
  alto la nota del README y deja los encargos al alcance de otro equipo de su red, sin
  aviso. La prueba de la POC se hizo desde la IP del propio equipo, el caso que el fallo
  anterior a la 28 no cubre. Dudoso, no comprobado: una página maliciosa abierta en el
  navegador del equipo podría llegar a la herramienta, que no tiene autenticación, por
  ejemplo con *DNS rebinding*.
- **Propuesta:** que la condición de D-7 obligue a que el arranque documentado compruebe
  la versión de Docker y no arranque por debajo de la 28; que se valide la cabecera
  `Host` (y el origen del WebSocket); que RNF-8 se pruebe desde otro equipo; y que el
  mapa reconozca que publicar en `127.0.0.1` ya lo decidió ADR-0002.
- **Nota (02/12/2026):** depende de revisar RNF-8 en el PRD (H-40 de
  `docs/prd/hallazgos-prd.md`): el diseñador propone relajarlo a «sin acceso desde
  internet». D-7 se decide después, con el requisito ya cambiado.
- **Decisión (02/12/2026):** RNF-8 se relajó a «Sin acceso desde internet» (H-40 del
  PRD) y D-7 se decidió en ADR-0007: puerto publicado solo en `127.0.0.1` y filtro de la
  cabecera `Host` en la aplicación. No se impone versión de Docker: el acceso desde la
  red local con Docker anterior a la 28 queda aceptado. No se filtra `Origin`, y la
  prueba de RNF-8 se hace desde un dispositivo fuera de la red local. El mapa reconoce en
  la condición de D-7 que publicar en `127.0.0.1` lo fijó ADR-0002.

### H-3 — El contenedor no hereda la zona horaria ni el usuario del equipo [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-6 (y D-1).
- **Qué ocurre:** D-6 solo contempla los directorios, pero el contenedor también tiene
  que tomar del equipo la zona horaria y el usuario con el que escribe.
- **Evidencia:** D-6, «Cómo se indican al arrancar los directorios del equipo»; RF-29,
  la fecha del contrato es el día de la generación; RF-2, el número lleva el año de
  creación; RF-22, la fecha de comienzo no es anterior a la fecha del contrato; RF-23,
  «el diseñador puede copiarlo donde quiera». Comprobado (28/11/2026): la imagen de la
  POC corre en UTC y como root. El `arrancar.sh` de la POC usaba `--user`, pero no está en
  ningún ADR.
- **Escenario de fallo:** un PDF generado entre las 00:00 y la 01:00 o las 02:00 (hora
  de España) sale con la fecha del día anterior, y RF-22 da por buena una fecha de
  comienzo errónea; un encargo creado el 1 de enero de madrugada recibe un número del
  año anterior. Como root, la base de datos y los PDF quedan como ficheros de root en el
  equipo; con un usuario fijo que no coincide con el del evaluador, no se puede escribir
  en el directorio montado y RNF-11 falla.
- **Propuesta:** ampliar D-6 a «qué toma el contenedor del equipo al arrancar»:
  directorios, zona horaria y usuario. Su condición exige fechas en la hora local del
  diseñador y ficheros escritos con el usuario del equipo.
- **Decisión (02/12/2026):** ADR-0008. D-6 pasa a «qué toma el contenedor del equipo al
  arrancar». Un script de arranque crea y monta los directorios (por defecto dentro del
  clon, ignorados por git), arranca con `--user` del usuario del equipo y publica en
  `127.0.0.1`; la imagen fija `TZ=Europe/Madrid`, con el supuesto de que el diseñador
  trabaja con la hora de la España peninsular.

### H-4 — Generar el PDF y bloquear el encargo son dos escrituras sin un orden decidido

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-11 (o D-5).
- **Qué ocurre:** la atomicidad de ADR-0005 cubre solo la base de datos; el PDF, su
  sustitución y el cambio de estado no tienen un orden fijado.
- **Evidencia:** RF-40, «Un encargo bloqueado coincide siempre con su último PDF»; RF-23,
  el PDF anterior con otro nombre se borra; ADR-0005, «cada cambio confirmado guarda el
  encargo entero en una sola transacción».
- **Escenario de fallo:** si la herramienta se cierra a mitad de generar, puede quedar
  un PDF a medias que el diseñador envía, un encargo con «PDF generado» sin su PDF, el
  PDF nuevo junto al anterior, o un encargo en preparación con un PDF de hoy en disco.
- **Propuesta:** que D-11 (o D-5) fije la secuencia: escribir el PDF a un fichero
  temporal, sustituir el final de forma atómica, guardar el estado y borrar el anterior;
  y qué estado es válido si se interrumpe a mitad.
- **Nota (01/12/2026):** se resuelve en D-11, porque la secuencia es de generar el PDF
  (ADR-0006, «Sobre las decisiones aplazadas»).

### H-5 — No hay una versión del esquema desde el principio [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-5.
- **Qué ocurre:** ADR-0005 acepta migraciones a mano, pero no dice cómo se registra la
  versión del esquema ni cuándo se aplican.
- **Evidencia:** ADR-0005, «las migraciones del esquema cuando cambie, se escriben y
  mantienen a mano»; RF-2, «Si se arranca con un directorio de datos sin encargos, la
  serie vuelve a empezar en el 25»; M-1, «corregirlo y repetir la medida»; RF-39 está en
  E5 (`docs/backlog/E5-corregir-oferta/README.md`), y E1 ya añade entregables del
  catálogo (RF-9).
- **Escenario de fallo:** las correcciones después de medir M-1 cambian el esquema; sin
  versión registrada, hay que borrar la base de datos, se pierden los encargos medidos y
  la serie de números vuelve a empezar, o se migra a ciegas. Si E1 guarda referencias al
  catálogo en lugar de copias, E5 tiene que cambiar el esquema.
- **Propuesta:** que D-5 fije desde la iteración 0 cómo se registra la versión del
  esquema (por ejemplo, `PRAGMA user_version`) y que las migraciones se apliquen al
  arrancar; y que el esquema guarde las copias de RF-39 desde E1, aunque la historia
  esté en E5.
- **Decisión (01/12/2026):** ADR-0006. Versión del esquema en `PRAGMA user_version`,
  migraciones numeradas que se aplican al arrancar, copia con `Connection.backup()` antes
  de migrar, no arrancar con una versión mayor, y copias del catálogo de RF-39 en el
  esquema desde E1.

### H-6 — El riesgo de la lista de 500 encargos está en la interfaz, no en la persistencia [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-4 y D-5.
- **Qué ocurre:** el disparador de RNF-6 está solo en ADR-0005, y ADR-0004 no menciona
  RNF-6.
- **Evidencia:** ADR-0005, «Que la lista de 500 encargos tarde más de 2 segundos
  (RNF-6)» y, en lo no comprobado, «cuánto tarda en la práctica la lista de 500
  encargos»; ADR-0003, interfaz con «clases de componentes reutilizables».
- **Escenario de fallo:** la consulta de 500 filas es trivial; lo caro es construir 500
  filas de componentes en el servidor y enviarlas por WebSocket. Si la lista tarda más de
  2 segundos, el disparador manda revisar la persistencia, que no tiene la culpa, y el
  ajuste real llega a la interfaz cuando ya está construida.
- **Propuesta:** medir la lista de 500 encargos de extremo a extremo, con la vista real,
  en la iteración 0, y llevar el disparador también a ADR-0004.
- **Decisión (01/12/2026):** ADR-0006. La lista de 500 encargos se mide de extremo a
  extremo en la iteración 0; si supera los 2 segundos, primero se mide dónde se va el
  tiempo: si es la consulta se revisa D-5, y si es dibujar la lista, la vista
  (ADR-0004). No hace falta reemplazar ADR-0004.

### H-7 — La prueba del PDF no cubre todo lo que pide RNF-4

- **Clasificación:** dudoso: D-11 sigue pendiente y puede exigir repetir la prueba; no
  es un defecto de lo decidido. Severidad: media.
- **Decisión afectada:** D-11 (y D-4, que da su condición por cumplida).
- **Qué ocurre:** las 20 variantes de la POC no incluyen encargos urgentes, todos los
  tipos de documentación ni el texto real de la plantilla, y la comprobación automática
  depende de una API interna.
- **Evidencia:** ADR-0004, POC 3, «20 variantes de RNF-4 (1 a 10 entregables, con y sin
  notas de 200 caracteres)»; nota de D-11 en el mapa: el límite de 9 pt, el detector de
  títulos sueltos no probado y la API interna de WeasyPrint; RNF-4 «Aplica a: RF-23 a
  RF-30», que incluye RF-26 y RF-27.
- **Escenario de fallo:** que ningún título de cláusula quedara solo al final de página
  puede deberse a que faltaban la cláusula de urgencias y el texto real; una
  actualización de WeasyPrint rompe la comprobación automática.
- **Propuesta:** que D-11 exija repetir la prueba con el texto real del contrato,
  encargos urgentes, toda la documentación y nombres largos, y que fije la versión de la
  librería mientras la comprobación dependa de una API interna. El límite de la nota va
  al PRD (H-39 de `docs/prd/hallazgos-prd.md`).

### H-8 — Los formatos españoles al escribir datos no los atiende ninguna decisión [RESUELTO]

- **Clasificación:** dudoso: la POC usó un campo de texto con su propio análisis de
  «0,2», que no depende del idioma del navegador, así que puede resolverse en los
  componentes sin decisión de arquitectura. Severidad: media.
- **Decisión afectada:** D-4, el mapa.
- **Qué ocurre:** «Fuera del mapa» trata los formatos españoles solo como salida.
- **Evidencia:** F-13, «castellano, con formatos españoles»; mapa, «el formato español
  de importes y fechas (decisión local de cada cambio)»; ADR-0004 no incluye F-13;
  RNF-10, «toda la interfaz y todo el PDF»; RF-14, horas con hasta 2 decimales.
- **Escenario de fallo:** si los campos numéricos o de fecha siguen el idioma del
  navegador, en uno en inglés no se acepta la coma o se ve «11/28/2026»; RNF-10 y RNF-2
  fallan, y corregirlo obliga a sustituir los campos en todas las vistas.
- **Propuesta:** sacar la entrada con formato español del «fuera del mapa» y
  condicionarla en D-4 o D-10, con una prueba de decimales y fechas en un navegador que
  no esté en castellano. No comprobado: si el selector de fecha de NiceGUI (Quasar) se
  puede fijar en castellano.
- **Decisión (07/12/2026):** ADR-0010. Regla de diseño: ningún campo depende del idioma
  del navegador; los números se escriben como texto que la aplicación interpreta a la
  española y la fecha como `dd/mm/aaaa`, con el calendario en castellano. Los tests de
  interfaz con `User` cubren la interpretación, y en la iteración 0 se comprueba una vez
  a mano con un navegador en inglés. El «fuera del mapa» deja el formato español solo
  para la salida.
