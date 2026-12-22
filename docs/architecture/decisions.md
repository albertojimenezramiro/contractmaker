# Decisiones de arquitectura

Fuentes: [PRD](../prd/prd.md), [backlog](../backlog/README.md).
Actualizado: 22/12/2026.

Este fichero dice qué hay que decidir, cuándo y qué está decidido. El porqué de cada
decisión está en su ADR.

## Factores (por prioridad)

| Id | Factor | Origen |
|---|---|---|
| F-1 | Una sola persona desarrolla, con Claude Code, y el MVP tiene que estar medido antes de abril de 2027 | Restricción del PRD (plazo, una sola persona), Equipo |
| F-2 | Semilla de un producto real: que se pueda mantener y ampliar | Horizonte |
| F-16 | Código en clases con responsabilidades separadas: interfaz por componentes reutilizables, dominio y persistencia aislados | Equipo |
| F-3 | El equipo domina Python (lo más reciente) y C++ con Qt/QML | Equipo |
| F-4 | Ejecución en local con Docker, sin servicios externos; en marcha en 15 minutos o menos en un Linux limpio | Restricción del PRD, RNF-11 |
| F-5 | Se evalúan el código, los tests y la documentación del repositorio, así que tiene que poder probarse bien | Restricción del PRD (proyecto final del máster) |
| F-6 | Sin acceso desde internet; se acepta el acceso desde la red local | RNF-8 |
| F-7 | Datos, PDF de salida y configuración propia en directorios del equipo; la configuración propia, fuera del repositorio | RF-23, RF-33, PA-1, restricción del PRD (datos reales del diseñador) |
| F-8 | Cálculos exactos al céntimo, con redondeo del medio céntimo | RNF-3 |
| F-9 | PDF firmado y con maquetación controlada: sin partir el presupuesto ni dejar títulos sueltos | RNF-4, RF-23 a RF-30 |
| F-10 | Cada cambio se guarda solo y no se pierde nada confirmado si la herramienta se cierra de golpe | RNF-7, RF-4 |
| F-11 | 1 segundo o menos para recalcular y 10 segundos o menos para generar el PDF | RNF-5 |
| F-12 | Escala pequeña: un usuario y 500 encargos | RNF-6, PRD §2 |
| F-13 | Pantalla de ordenador de 1366 × 768 o mayor; castellano, con formatos españoles | RNF-9, RNF-10 |
| F-14 | Al usuario le da igual que se abra en el navegador o en una ventana propia | Usuario |
| F-15 | La mantiene el propio diseñador, `[SUPUESTO]` sin coste de operación | Operación |

## Mapa

| Id | Decisión | Nivel | Estado | Depende de | Plazo | Condición que deben respetar las fundacionales |
|---|---|---|---|---|---|---|
| D-1 | Empaquetado y ejecución: imagen Docker construida desde el repositorio, en local y sin servicios externos | Fundacional | Dada → [ADR-0001](adr/0001-docker-local.md) | — | — | — |
| D-2 | Tipo de aplicación: se abre en el navegador del equipo o en una ventana propia | Fundacional | Decidida → [ADR-0002](adr/0002-web-local.md), modificada por [ADR-0013](adr/0013-sin-acceso-desde-internet-filtro-host-en-tests.md) | D-1 | — | — |
| D-3 | Forma de la arquitectura: cómo se separan la interfaz, la lógica del dominio (cálculos y contrato) y el guardado, y en cuántos procesos | Fundacional | Decidida → [ADR-0003](adr/0003-proceso-unico-capas.md) | D-2 | — | — |
| D-4 | Lenguaje y framework | Fundacional | Decidida → [ADR-0004](adr/0004-python-nicegui.md) | D-2, D-3 | — | — |
| D-5 | Persistencia: qué se guarda (encargos, con la copia de los valores del catálogo), dónde y cómo se guarda cada cambio | Fundacional | Decidida → [ADR-0016](adr/0016-sqlite-repositorio-totales-durabilidad-ante-apagon.md) | D-4 | — | — |
| D-6 | Qué toma el contenedor del equipo al arrancar: directorios (datos, salida de los PDF y configuración propia), usuario y zona horaria | Transversal | Decidida → [ADR-0015](adr/0015-script-de-arranque-aviso-directorio-de-red.md) | D-1, D-5 | antes de E1 | que la herramienta lea y escriba en directorios montados desde el equipo, locales y no de red |
| D-7 | Cómo se impide el acceso desde internet | Transversal | Decidida → [ADR-0013](adr/0013-sin-acceso-desde-internet-filtro-host-en-tests.md) | D-2, D-6 | antes de E1 | que el arranque documentado publique el puerto solo en `127.0.0.1` (ADR-0002), sin cuentas ni contraseñas |
| D-8 | Formato de los ficheros de catálogos y de datos del diseñador | Transversal | Decidida → [ADR-0009](adr/0009-configuracion-en-toml.md) | D-4, D-6 | antes de E1 | que la configuración se lea de ficheros de texto que se editan fuera de la herramienta, de un directorio propio montado en solo lectura o, si no se indica, de los de ejemplo de la imagen |
| D-9 | Cómo se representan, se redondean y se guardan las cantidades que entran en un cálculo: horas, tarifas e importes | Transversal | Decidida → [ADR-0012](adr/0012-decimal-y-texto-en-sqlite.md) | D-4 | antes de E1 | que el lenguaje permita aritmética decimal exacta y que la persistencia guarde horas, tarifas e importes sin perder exactitud (como texto del decimal o en enteros) |
| D-10 | Estrategia de tests: qué se prueba, a qué nivel y cómo se automatiza | Transversal | Decidida → [ADR-0010](adr/0010-tests-en-tres-niveles-sin-navegador.md), modificada por [ADR-0021](adr/0021-tests-con-navegador-real.md) | D-3, D-4 | antes de E1 | que los cálculos y el contrato se puedan probar sin la interfaz, la carga de la configuración sin arrancar la aplicación, y la interfaz de forma automática |
| D-11 | Cómo se genera el PDF del contrato a partir del texto de la plantilla, con la firma y sin partir el presupuesto ni dejar títulos sueltos | Acotada | Decidida → [ADR-0023](adr/0023-pdf-con-jinja2-y-weasyprint.md) | D-1, D-4 | antes de E3 | que el lenguaje y el contenedor permitan generar PDF en local, sin servicios externos, con control de saltos de página e imágenes, en 10 segundos o menos |
| D-12 | Integración continua: qué se ejecuta en cada cambio (construir la imagen, pasar los tests) y dónde | Transversal | Decidida → [ADR-0011](adr/0011-integracion-continua-github-actions.md), modificada por [ADR-0021](adr/0021-tests-con-navegador-real.md) | D-1, D-10 | antes de E1 | que la construcción y los tests se ejecuten sin intervención, dentro del contenedor |
| D-13 | Coherencia de la interfaz: dónde vive el tema, cómo se vigila y cómo se declaran y se miran los estados de cada componente | Transversal | Decidida → [ADR-0017](adr/0017-tema-y-catalogo-de-estados.md) | D-4, D-10 | antes de E1-1.3 | que el producto no muestre nada de desarrollo y que todo corra dentro del contenedor |
| D-14 | Cómo se informa de un fallo al guardar: qué error cruza las capas y qué ve el diseñador | Transversal | Dada (existente) → [ADR-0018](adr/0018-fallo-al-guardar-error-del-dominio.md) | D-3, D-5 | antes de E1-H3 | que la interfaz no dependa del mecanismo de persistencia (ADR-0016) |
| D-15 | Cómo se guardan las fechas | Transversal | Dada (existente) → [ADR-0019](adr/0019-fechas-como-texto-iso.md) | D-5 | antes de E3 | que la fecha guardada no dependa del formato de pantalla |
| D-16 | En qué nivel se prueba cada regla y con qué valores | Transversal | Decidida → [ADR-0020](adr/0020-nivel-y-valores-de-los-tests.md) | D-10 | antes de E2 | — |
| D-17 | Una capa de tests con navegador real: para qué, con qué herramienta y dónde se ejecuta | Transversal | Decidida → [ADR-0021](adr/0021-tests-con-navegador-real.md) | D-10, D-12 | antes de E2 | que corra sin intervención y dentro del contenedor, sin cambiar la imagen de producción |
| D-18 | Integridad de las referencias entre tablas: si SQLite comprueba las claves foráneas y cómo se borra y se vuelve a escribir lo que cuelga de un encargo al guardarlo | Transversal | Decidida → [ADR-0022](adr/0022-claves-foraneas-comprobadas.md) | D-5 | antes de E2-H1.T2 | — |

Notas del mapa:

- D-2: el PRD deja el tipo de aplicación abierto a propósito. Solo exige que se use en
  un ordenador (§2, «Dispositivo: solo ordenador»), que solo se acceda desde el equipo
  del diseñador (RNF-8, relajado el 02/12/2026 a «sin acceso desde internet») y una pantalla de 1366 × 768 o mayor (RNF-9); al usuario le da
  igual la forma (F-14). Tiene que encajar con D-1: usarla desde el contenedor sin
  pasos manuales que rompan los 15 minutos (F-4) y poder cumplir F-6.
- D-4: la persona propone como candidatos Streamlit, NiceGUI y C++ con Qt/QML; se
  evalúan con `/arch-decisions:make-decision`. Con D-2 (aplicación web local), la vía
  C++ con Qt/QML de escritorio queda prácticamente fuera. Con D-3 (ADR-0003), el
  framework tiene que permitir: dirigir la interfaz desde el servidor en un solo
  proceso, con eventos por campo y actualización parcial de lo que se ve; construir la
  interfaz con clases de componentes reutilizables que se componen en vistas; y probar
  la interfaz de forma automática. La prueba de concepto de D-11 se hace al evaluar D-4,
  como parte de esa decisión.
  Decidida (28/11/2026): Python 3.14 con NiceGUI. La prueba de concepto, en la rama
  `poc/d4-nicegui` (sin fusionar), pasó sus tres preguntas; el resultado está en la
  verificación de ADR-0004.
- D-5: la persona propone como candidatos SQLite y un ORM de Python. Con D-3
  (ADR-0003), el dominio no puede depender del mecanismo de persistencia.
  Decidida (28/11/2026): SQLite con el módulo `sqlite3`, detrás de un repositorio; cada
  cambio confirmado guarda el encargo entero en una transacción. La prueba de cierre
  forzado y de la lista de 500 encargos queda para la iteración 0.
  Revisada (01/12/2026) tras la revisión adversarial: ADR-0006 reemplaza a ADR-0005 y
  añade una sola instancia de cada encargo en el proceso, el bloqueo de RF-40 en el
  dominio, el esquema versionado con copia antes de migrar y las copias del catálogo
  desde E1 (H-1, H-5, H-6).
  Revisada (07/12/2026) tras la segunda revisión adversarial: ADR-0014 reemplaza a
  ADR-0006 y añade que el importe total de la lista lo calcula el dominio al listar, y
  que horas y tarifas se guardan como texto (ADR-0012) (H-12).
  Revisada (11/12/2026) tras la revisión adversarial del código de I0-T2: ADR-0016
  reemplaza a ADR-0014 y cambia la durabilidad a `synchronous=EXTRA`, porque con `FULL`
  el último cambio confirmado puede perderse en un apagón (AR-2).
- D-11: generar el PDF es el final del recorrido y RNF-4 es exigente con la
  maquetación; por eso su prueba de concepto se adelanta a D-4. La persona propone como
  enfoque candidato componer el contrato como una página HTML con plantillas (Jinja2) y
  convertirla después a PDF. La prueba de concepto de D-4 (ADR-0004) lo comprobó con
  Jinja2 y WeasyPrint 70.0 dentro del contenedor: de 0,3 a 0,6 s y sin defectos en las
  20 variantes de RNF-4. Deja tres cosas para esta decisión:
  - el título del presupuesto y su frase de entrada tienen que ir con la tabla, que no
    se parte; con 10 entregables con notas de 200 caracteres hizo falta bajar la tabla
    a 9 pt para que todo cupiera en una página. Es el límite de texto que aguanta el
    presupuesto;
  - la comprobación automática del presupuesto partido y del título separado de su
    tabla funciona (se probó quitando las reglas de salto), pero la de títulos de
    cláusula solos al final de página no se pudo probar: ninguna variante lo provocó.
    Para ese defecto, la medida sigue siendo la revisión visual de RNF-4;
  - esa comprobación usa una API interna de WeasyPrint.

  Decidida (22/12/2026): plantilla HTML con Jinja2, convertida a PDF con WeasyPrint. La
  comprobación pasa a la API pública, la base de datos se escribe la última al generar
  (H-4) y la prueba con el texto real queda para el primer ticket que genere el contrato
  completo (H-7).
- D-13: surge al escribir la [guía de interfaz](../interfaz.md) (16/12/2026). La guía
  decide el aspecto y los patrones, que no son arquitectura; este ADR decide lo técnico
  que la sostiene: el tema en un módulo, el test de colores y el catálogo de estados como
  programa aparte.
- D-17: nace de AR-1 de E1-H4.T5, un fallo que el fixture `User` no podía ver, y del
  disparador de ADR-0010. La prueba de concepto está en la rama `poc/e2e-playwright` (sin
  fusionar).
- D-18: nace de AR-2 de la revisión adversarial de E1-H4.T2, aplazado a E2. Se decidió
  (21/12/2026) al diseñar cómo se guardan las horas de E2-H1, porque fija una regla para
  cada tabla que añadan las historias siguientes.
- Fuera del mapa: la autenticación (un solo usuario y sin acceso desde internet: lo
  cubre D-7); el formato español de importes y fechas, al mostrarlos y al escribirlos
  (lo fijan la [guía de interfaz](../interfaz.md) y ADR-0010);
  las copias de seguridad (las hace el diseñador, PA-5). RNF-1 y RNF-2 pesan en el
  diseño de la interfaz, no en la arquitectura. El texto de la plantilla del contrato y
  el contenido de los catálogos son contenido: entran como datos en D-11 y D-8.
