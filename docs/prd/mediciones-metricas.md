# Mediciones de las métricas

Registro de las mediciones que deciden si el MVP ha funcionado. Aquí se apuntan las
peticiones de encargo, la línea base con el proceso actual de LibreOffice y las ofertas
preparadas con la herramienta. De estos datos salen [M-1](prd.md#m-1--preparar-una-oferta-deja-de-costar-casi-una-hora)
(tiempo de preparar una oferta), [M-2](prd.md#m-2--los-contratos-salen-sin-retoques)
(contratos que salen sin retoques) y RNF-2 (uso sin instrucciones), y se resuelve PA-3
(línea base real). Las peticiones las escriben otras personas, para que el diseñador no
prepare ofertas para encargos que él mismo ha imaginado. La revisión es en abril de 2027.

Las reglas son las del PRD. Si este documento y el PRD discrepan, manda el PRD.

## Cómo se mide

Resumen de la definición de M-1, para tenerlo delante con el cronómetro:

- **Arranca** al crear el encargo.
- **Se para** al empezar a poner las órdenes en el primer entregable, y **se reanuda**
  cuando están puestas todas las horas. Si al corregir se vuelven a tocar órdenes u
  horas, también se para.
- **Cuenta** duplicar el bloque de cada entregable en LibreOffice, o añadir el entregable
  en la herramienta. Escribir horas, quitar las órdenes que sobran y añadir las que faltan
  queda dentro de la pausa.
- **Orden:** con la herramienta, añadir todos los entregables, con sus notas, antes de
  poner las órdenes del primero. Si no se sigue ese orden, se apunta en la medición.
- **Catálogo:** si para atender la oferta hay que editar un fichero del catálogo, el
  tiempo de editarlo y reiniciar cuenta, también durante la pausa. Se apunta cuántas
  veces y por qué.
- **Termina** cuando el PDF está listo para enviar: revisado y sin nada que cambiar.
- **Correcciones:** si al revisar el PDF hay que cambiar algo y volver a generarlo, ese
  tiempo cuenta.
- **Retoques fuera:** lo que haya que corregir fuera de la herramienta (o fuera del flujo
  de LibreOffice) no cuenta en el tiempo; se apunta como retoque para M-2, con su motivo.
- **Tiempo total:** solo en el Encargo 1, se mide además el tiempo sin ninguna pausa.

Leer la petición antes de crear el encargo no cuenta.

## Encargo 1 — Línea base

### Origen

- **Escrita por:** LFF
- **Recibida el:** 25/11/2026
- **Papel en la medición:** línea base. Se prepara ahora en LibreOffice y se repite con
  la herramienta cuando el MVP esté terminado.
- **Permiso para publicar el texto:** sí

### Petición literal

> Quiero dos imágenes del salón de mi casa con la nueva decoración, para ver cómo va a quedar
> y uno de vista superior, pero en 3D.

### Aclaraciones

Respuestas de LFF el 25/11/2026:

- Salón de 4,5 x 5,5 m; 2,65 m de altura.
- ventanal de 3 m con 4 ventanas oscilobatientes, en aluminio verde oscuro.
- paredes en pintura plástica color vainilla. suelo en tarima de madera marrón claro, tablas 1 x 0,15 m.
- sofá específico, con chaisselong derecha, incluye modelado para que sea similar.
- mueble de tv genérico, con almacenamiento. Almacenamiento superior colgado.
- iluminación natural diurna. Focos.
- radiador 1,5 m.
- puerta lacada en blanco, con cristal y manivela.

### Documentación aportada

Ninguna.

### Medición con LibreOffice

> La hoja de presupuesto y el contrato resultantes se guardan en `mediciones/encargo-1/`.
> **No abrirlos antes de repetir el encargo con la herramienta.**

| Campo | Valor |
|---|---|
| Fecha | 26/11/2026 |
| Tiempo con pausa (min) | 53 |
| Tiempo total, sin pausas (min) | 62 |
| Número de entregables | se rellena al repetir el encargo con la herramienta |
| Tipos de documentación | se rellena al repetir el encargo con la herramienta |
| Número de correcciones | 0 |
| Consultas a documentación | 5 |
| Fallos de combinación de correspondencia (y tiempo aproximado) | no cogía el fichero de datos (5 minutos) |
| Retoques fuera del flujo (y motivo) | 3: tres fechas que salían como número entero en lugar de fecha, editadas a mano en el documento combinado |

**En qué paso se va el tiempo:** No hay un paso que absorba mucho más tiempo que otros,
todos contribuyen. Los que más: el ajuste del objeto OLE con el presupuesto, la inserción
de los textos con los entregables y la especificación de proyecto, el ajuste de las
celdas que luego entran en la tabla de registros de clientes. También solucionar
pequeñas diferencias entre la guía y el software de LibreOffice, fruto de
actualizaciones del software con respecto a cuando se hizo la guía.

### Medición con la herramienta

| Campo | Valor |
|---|---|
| Fecha | |
| Días desde la oferta anterior con la herramienta | |
| Tiempo con pausa (min) | |
| Tiempo total, sin pausas (min) | |
| Consultas a documentación (RNF-2) | |
| Número de entregables | |
| Tipos de documentación | |
| Número de correcciones | |
| Ediciones del catálogo (y motivo) | |
| Retoques fuera de la herramienta (y motivo) | |

**Notas:**

<Notas.>

## Encargo 2

### Origen

- **Escrita por:** LFF
- **Recibida el:** 25/11/2026
- **Papel en la medición:** solo con la herramienta.
- **Permiso para publicar el texto:** sí

### Petición literal

> Dos imágenes del baño con la nueva mampara y el mueble de lavabo

### Aclaraciones

Respuestas de LFF el 25/11/2026:

- baño de 2,5 x 3,5 m, con lamas en techo a 2,2 m.
- encimera carga mineral blanca.
- mampara en dos piezas mitad y mitad, fija más deslizante, en negro.
- iluminación artificial con foco.
- inodoro en suelo.
- radiador toallero.
- puerta lacada en blanco.

### Documentación aportada

<Ficheros en `mediciones/encargo-2/`.>

### Medición con la herramienta

| Campo | Valor |
|---|---|
| Fecha | |
| Días desde la oferta anterior con la herramienta | |
| Tiempo con pausa (min) | |
| Consultas a documentación (RNF-2) | |
| Número de entregables | |
| Tipos de documentación | |
| Número de correcciones | |
| Ediciones del catálogo (y motivo) | |
| Retoques fuera de la herramienta (y motivo) | |

**Notas:**

<Notas.>

## Encargo 3

### Origen

- **Escrita por:** LFF
- **Recibida el:** 25/11/2026
- **Papel en la medición:** solo con la herramienta.
- **Permiso para publicar el texto:** sí

### Petición literal

> dos imágenes de la cocina abierta con una isla como la que vimos en el catálogo de muebles de cocina.

### Aclaraciones

Respuestas de LFF el 25/11/2026:

- muebles en madera clara, hasta el techo.
- 5 x 6 m con techo a 2,5 m
- isla con encimera de piedra en blanco, tipo mármol
- tablero mesa en madera clara + dos taburetes genéricos
- iluminación diurna + artificial con focos
- lámparas colgantes genéricas en mesa

### Documentación aportada

<Ficheros en `mediciones/encargo-3/`.>

### Medición con la herramienta

| Campo | Valor |
|---|---|
| Fecha | |
| Días desde la oferta anterior con la herramienta | |
| Tiempo con pausa (min) | |
| Consultas a documentación (RNF-2) | |
| Número de entregables | |
| Tipos de documentación | |
| Número de correcciones | |
| Ediciones del catálogo (y motivo) | |
| Retoques fuera de la herramienta (y motivo) | |

**Notas:**

<Notas.>

## Encargo 4

### Origen

- **Escrita por:** LFF
- **Recibida el:** 26/11/2026
- **Papel en la medición:** solo con la herramienta.
- **Permiso para publicar el texto:** sí

### Petición literal

> imágenes del apartamento para el proyecto de home staging; una imagen por estancia: dos habitaciones + salón cocina + cuarto de baño

### Aclaraciones

Respuestas de LFF el 26/11/2026:

- apartamento 60 metros cuadrados.
- muebles baratos tipo ikea, sencillos y prácticos.
- iluminación nocturna + artificial con focos.
- dormitorio pequeño con literas y mesa de estudio bajo la ventana.
- paredes pintadas en blanco + techo en blanco + suelo de tarima oscura.

### Documentación aportada

<Ficheros en `mediciones/encargo-4/`.>

### Medición con la herramienta

| Campo | Valor |
|---|---|
| Fecha | |
| Días desde la oferta anterior con la herramienta | |
| Tiempo con pausa (min) | |
| Consultas a documentación (RNF-2) | |
| Número de entregables | |
| Tipos de documentación | |
| Número de correcciones | |
| Ediciones del catálogo (y motivo) | |
| Retoques fuera de la herramienta (y motivo) | |

**Notas:**

<Notas.>

## Resumen de resultados

Se rellena en la revisión de abril de 2027.

| Comprobación | Umbral | Resultado | ¿Cumple? |
|---|---|---|---|
| M-1: media con pausa de los 4 encargos con la herramienta | Objetivo ≤ 1/3 de la línea base con pausa; abandono ≥ 2/3 | | |
| M-1: minutos con pausa por entregable (si la media de entregables difiere de la línea base) | Objetivo ≤ 1/3 de la línea base por entregable; abandono ≥ 2/3 | | |
| M-1: condición adicional, tiempo total del Encargo 1 | Con la herramienta ≤ con LibreOffice | | |
| M-1: separación entre ofertas | ≥ 2 semanas, y al menos una tras un mes sin preparar ofertas con la herramienta | | |
| Catálogos: ofertas en las que hubo que editar el catálogo | Con 2 o más de 4, se revisa el supuesto | | |
| M-2: contratos con retoques fuera de la herramienta | Objetivo 0 de 4; abandono 2 o más de 4 | | |
| RNF-2: consultas a documentación en la oferta tras un mes | 0 | | |

**Decisión:**

<Qué se decide y por qué. Si M-1 o M-2 caen entre los umbrales, en qué paso se va el
tiempo o qué causó el retoque, y qué se corrige.>
