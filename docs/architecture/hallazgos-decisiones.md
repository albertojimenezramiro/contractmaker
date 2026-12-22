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

### H-4 — Generar el PDF y bloquear el encargo son dos escrituras sin un orden decidido [RESUELTO]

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
- **Decisión (22/12/2026):** ADR-0023. Se compone el PDF en memoria, se escribe en un
  fichero temporal, se sustituye el definitivo de forma atómica, se borra el anterior si
  tenía otro nombre y, lo último, se guardan el bloqueo, la fecha y el nombre del fichero.
  El borrado va antes de guardar, al revés que en la propuesta, para que un cierre entre
  los dos pasos no deje un PDF anterior que ya nadie borraría. Si se interrumpe a mitad, el
  encargo sigue en preparación.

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

### H-7 — La prueba del PDF no cubre todo lo que pide RNF-4 [RESUELTO]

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
- **Decisión (22/12/2026):** ADR-0023. El primer ticket que genere el contrato completo
  repite la prueba con el texto real, toda la documentación y nombres largos; los encargos
  urgentes se prueban en E4. La comprobación automática usa la API pública
  (`Page.anchors`), y WeasyPrint va con versión exacta.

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

## Revisión adversarial de la arquitectura 07/12/2026

Revisión hecha por el subagente `decisions-reviewer`, sin el contexto de la conversación
en la que se tomaron las decisiones, sobre el mapa, los ADR 0001 a 0011, el PRD, el
backlog y el C4. Se verificaron todas las citas; la cabecera `Host` del fixture `User`,
en el código de NiceGUI 4.1.0. No se descartó ningún hallazgo. Van de más a menos
severo.

### H-9 — D-9 se decide después de la primera épica que guarda tarifas e importes [RESUELTO]

- **Clasificación:** confirmado. Severidad: alta.
- **Decisión afectada:** D-9 (y D-5, D-8, que ya la presuponen).
- **Qué ocurre:** el plazo de D-9 es «antes de E2», pero E1 ya guarda tarifas y muestra
  importes, y el esquema versionado existe desde la iteración 0.
- **Evidencia:** mapa, «D-9 | Cómo se representan los importes y se redondean | […] |
  antes de E2»; E1 incluye «RF-1, RF-2, RF-4, RF-5, RF-6, RF-9, RF-10, RF-11, RF-12,
  RF-32» (`docs/backlog/E1-crear-encargo/README.md`); RF-5, la lista con el «importe
  total»; RF-32, «las 29 órdenes de trabajo, cada una con un código único, descripción y
  tarifa»; ADR-0006, «Copias del catálogo desde E1 (H-5): el esquema guarda desde el
  principio […] la descripción y la tarifa fijadas de cada orden en el encargo»;
  ADR-0009 ya fija parte de D-9: tarifas como `Decimal` y «como mucho 2 decimales».
- **Escenario de fallo:** en E1 se crean las columnas de la tarifa fijada y del total, y
  el cargador del catálogo produce objetos del dominio con importes, sin D-9. El tipo se
  elige sobre la marcha (en SQLite, `REAL` o `NUMERIC`, que ADR-0006 reconoce que puede
  convertir valores). Si D-9 decide después céntimos enteros o texto, hay que migrar el
  esquema de E1 y cambiar el cargador y el dominio.
- **Propuesta:** adelantar D-9 a «antes de E1» (iteración 0), y decidirla junto con H-10.
- **Decisión (07/12/2026):** ADR-0012. D-9 pasa a «antes de E1»; horas, tarifas e
  importes en `Decimal` y guardados como texto en SQLite.

### H-10 — Las horas no tienen una representación exacta decidida [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-9 (y D-5).
- **Qué ocurre:** D-9 y la regla de exactitud de ADR-0006 solo hablan de importes; las
  horas, que deciden importes y plazos, quedan fuera.
- **Evidencia:** mapa, condición de D-9, «que la persistencia guarde los importes sin
  perder exactitud (como texto del decimal o en céntimos enteros)»; ADR-0006, «las
  órdenes de cada entregable con sus horas» y «los importes se guardan como texto del
  decimal o en céntimos enteros»; RF-14, «un número de horas que admite hasta 2
  decimales»; RF-18, «33,2 h dan 5 días laborables y 32 h dan 4»; RF-15, «0,33 horas a
  22,50 €/h dan 7,43 € (7,425)».
- **Escenario de fallo:** si las horas se guardan o se suman en coma flotante, una suma
  que debería dar 32 h queda en 32,000000000000004 h, se redondea hacia arriba a 5 días
  en lugar de 4 y el plazo de cambios pasa de 8 a 10 días; los casos de medio céntimo
  dependen del error de representación. RNF-3 exige 0 diferencias en días y en céntimos.
- **Propuesta:** ampliar D-9 y su condición a toda cantidad que entra en un cálculo
  (horas, tarifas e importes): se representa, se suma y se guarda de forma exacta.
- **Decisión (07/12/2026):** ADR-0012. D-9 y su condición se amplían a horas, tarifas e
  importes: `Decimal` en el dominio, redondeo solo en un módulo de cálculo, trampa
  `FloatOperation` contra los `float` y columnas `TEXT` en SQLite.

### H-11 — El filtro de `Host` rompe los tests de interfaz con `User` [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-7 (ADR-0007) frente a D-10 (ADR-0010).
- **Qué ocurre:** la aplicación solo acepta `127.0.0.1` y `localhost` en `Host`, y el
  fixture `User` de NiceGUI manda otro nombre.
- **Evidencia:** ADR-0007, «la aplicación rechaza las peticiones cuya cabecera `Host` no
  sea `127.0.0.1` ni `localhost`»; su verificación se hizo con peticiones directas, no
  con los tests de la prueba de concepto, que son anteriores (27/11/2026 frente a
  01/12/2026); ADR-0010, «`tests/ui`: con el fixture `User`». Comprobado en
  NiceGUI 4.1.0: `nicegui/testing/user_plugin.py`, línea 36, crea el cliente con
  `base_url='http://test'`, así que manda `Host: test`.
- **Escenario de fallo:** con el filtro activo, cada test de interfaz recibe un 400.
  Desactivar el filtro en los tests hace que el test del filtro deje de probar la
  configuración real.
- **Propuesta:** decidir cómo se configura el filtro en los tests sin dejar de probar la
  configuración real (por ejemplo, una lista de nombres admitidos que solo el entorno de
  test amplía con `test`, y un test del filtro con la configuración de producción), y
  verificarlo en la iteración 0.
- **Decisión (07/12/2026):** ADR-0013, que reemplaza a ADR-0007. Los tests de interfaz
  sustituyen el fixture `user` para presentarse como `localhost` y pasan por el filtro
  real, sin ajustes en producción; un test aparte comprueba el 400 con un `Host` ajeno.
  Comprobado en NiceGUI 4.1.0.

### H-12 — No está decidido de dónde sale el importe total de la lista de encargos [RESUELTO]

- **Clasificación:** confirmado. Severidad: media.
- **Decisión afectada:** D-5 (ADR-0006), con ADR-0003.
- **Qué ocurre:** ADR-0006 dice que el resumen de la lista sale de una consulta, pero el
  total depende de reglas que, según ADR-0003, son del dominio.
- **Evidencia:** ADR-0006, «listar el resumen de RF-5» y «F-12, el resumen de la lista
  sale de una consulta»; ADR-0003, «Dominio: cálculos, plazos, numeración y montaje del
  contrato. No depende de la interfaz ni de la persistencia»; RF-5, «importe total» en
  cada fila; RNF-6, «2 segundos o menos» con 500 encargos.
- **Escenario de fallo:** el total depende del redondeo de cada orden, el recargo, el
  IVA y la urgencia (RF-15, RF-17, RF-37). Hay tres vías y ninguna está escrita: SQL
  repite las reglas fuera del dominio y puede no coincidir al céntimo con el desglose y
  el PDF; se guarda un total ya calculado, que hay que mantener al día y recalcular en
  las migraciones; o se cargan los 500 encargos enteros en el dominio, sin medir contra
  RNF-6. Elegir mal en E1 obliga a rehacer el repositorio o la lista.
- **Propuesta:** que D-5 diga que el total lo calcula siempre el dominio (al guardar,
  persistido como dato derivado, o al listar) y que la medición de RNF-6 de la iteración
  0 cubra esa vía.
- **Decisión (07/12/2026):** ADR-0014, que reemplaza a ADR-0006. El total de la lista lo
  calcula el dominio al listar, con el mismo módulo de cálculo que el desglose y el PDF;
  no se guardan importes calculados. Medido: unos 130 ms para 500 encargos en el peor
  caso. Si la medición de RNF-6 de la iteración 0 muestra que cargar y calcular se come
  el margen, se pasa a guardar el total como dato derivado.

### H-13 — Las comprobaciones de los ADR dependen de una iteración 0 que no está en el backlog [RESUELTO]

- **Clasificación:** confirmado: la iteración 0 se dio por hecha en la conversación,
  pero no está escrita. Severidad: media.
- **Decisión afectada:** el mapa y el backlog (D-5, D-6, D-7, D-10, D-12).
- **Qué ocurre:** varios ADR remiten a la iteración 0 para verificar lo que no se pudo
  comprobar sobre el papel, y el orden de entrega del backlog empieza en E1.
- **Evidencia:** ADR-0006, «En la iteración 0, el esqueleto andante, se comprueba que un
  cierre forzado conserva todos los cambios confirmados, que dos pestañas con el mismo
  encargo no se pisan, […] y cuánto tarda la lista de 500 encargos de extremo a
  extremo»; ADR-0007, la prueba de RNF-8 desde un móvil con datos; ADR-0008, NiceGUI con
  un usuario sin permisos; ADR-0010, el navegador en inglés y `locale` en `ui.date`;
  ADR-0011, el tiempo de construcción en GitHub; `docs/backlog/README.md`, «| 1 | E1 ·
  Crear un encargo y elegir lo que incluye | — |», sin iteración 0.
- **Escenario de fallo:** varias de esas pruebas son disparadores de decisiones
  fundacionales (la lista de 500 encargos, la instancia única, la durabilidad). Sin un
  hueco en la planificación se hacen tarde o no se hacen, y un fallo descubierto con E1
  a medias obliga a rehacer la persistencia o la vista con el plazo encima.
- **Propuesta:** añadir la iteración 0 al orden de entrega del backlog, con la lista de
  comprobaciones de los ADR como criterio de terminado.
- **Decisión (07/12/2026):** el backlog añade I0, «Esqueleto andante (habilitador)», en
  el puesto 0 del orden de entrega, y E1 pasa a depender de I0. No es una épica: no tiene
  historias de usuario y se divide directamente en tickets técnicos, que pasan a
  OpenSpec. Su criterio de terminado es la lista de comprobaciones de los ADR
  (`docs/backlog/I0-esqueleto-andante/README.md`).

### H-14 — ADR-0002 sigue exigiendo Docker 28 y no dice que ADR-0007 lo cambió [RESUELTO]

- **Clasificación:** confirmado. Severidad: media-baja.
- **Decisión afectada:** D-2 (ADR-0002) y D-7 (ADR-0007).
- **Qué ocurre:** ADR-0002 sigue «Aceptado» sin ninguna nota, y exige una versión de
  Docker que ADR-0007 dejó de imponer.
- **Evidencia:** ADR-0002, «exige Docker 28.0.0 o posterior, que el README tendrá que
  indicar», su contexto con el RNF-8 anterior y su disparador, «que otro equipo de la
  red consiga abrir la herramienta»; ADR-0007, «No se impone versión de Docker» y
  «Sobre ADR-0002: su mecanismo sigue valiendo y no se reemplaza».
- **Escenario de fallo:** quien escriba el README a partir de ADR-0002 exige Docker 28 o
  posterior, y un evaluador con el Docker de su distribución tiene que instalar el
  oficial, lo que alarga RNF-11; el disparador de ADR-0002 saltaría con un
  comportamiento que RNF-8 ya acepta.
- **Propuesta:** como los ADR aceptados solo cambian de estado, poner en ADR-0002 el
  estado «Aceptado; modificado por ADR-0007 (versión de Docker y disparador)» y anotarlo
  en el mapa, o reemplazarlo formalmente.
- **Decisión (07/12/2026):** ADR-0013 dice qué deja de valer en ADR-0002 (Docker 28 y su
  disparador); ADR-0002 pasa a «Aceptado; modificado por ADR-0013 (versión de Docker y
  disparador)» y el mapa lo indica en D-2.

### H-15 — La condición «locales y no de red» de D-6 no se aplica en el script [RESUELTO]

- **Clasificación:** confirmado. Severidad: media-baja.
- **Decisión afectada:** D-6 (ADR-0008).
- **Qué ocurre:** ADR-0008 permite mover el directorio de datos y no dice cómo se respeta
  que sea local.
- **Evidencia:** mapa, condición de D-6, «directorios montados desde el equipo, locales
  y no de red»; ADR-0006, «SQLite no es fiable sobre sistemas de ficheros de red»;
  ADR-0008, «Se pueden cambiar con variables de entorno o argumentos, por ejemplo para
  guardar los datos reales fuera del clon», sin nada en la decisión ni en las
  consecuencias sobre esa condición.
- **Escenario de fallo:** el diseñador apunta el directorio de datos a un recurso de red
  o a una carpeta sincronizada para tener sus datos reales fuera del clon; pierde la
  durabilidad de RNF-7, puede corromper la base de datos y perder los encargos medidos
  para M-1.
- **Propuesta:** como mínimo, que el README lo advierta junto a la opción de cambiar el
  directorio; como mucho, que el script avise si el directorio está en un sistema de
  ficheros de red.
- **Decisión (07/12/2026):** ADR-0015, que reemplaza a ADR-0008. El script mira con
  `findmnt` el tipo del sistema de ficheros del directorio de datos y, si es de red o
  FUSE (`nfs*`, `cifs`, `smb*`, `fuse.*`), avisa y arranca igualmente; el README advierte
  además de las carpetas sincronizadas, que no se pueden detectar.
