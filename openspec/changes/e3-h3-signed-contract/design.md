# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- `Designer.signature` es `bytes | None`, y `_read_signature` acepta cualquier contenido. Sin
  `firma.png` la herramienta arranca y avisa; un `firma.png` que no se puede leer impide arrancar.
- `Job.contract_obstacles` da lo que le falta al encargo, y `OpenJobs.contract_obstacles`, lo mismo con
  la fecha de hoy. E3-H1.T6 lo convierte en el aviso de la página y lo pone al día con
  `JobSaver.on_save`. El encargo no conoce al diseñador.
- `ContractPdfRenderer` ya recibe al `Designer`. WeasyPrint solo puede leer los ficheros de su paquete,
  y dos tests comprueban que cualquier otra dirección, también `data:`, detiene el contrato.
- «Conformidad» es el último apartado, con los nombres en dos celdas y un hueco para firmar.

**Prueba desechable del 23/12/2026**, con WeasyPrint 70.0 y la imagen de test.

*Qué pasa con cada fichero.* «Pillow» es abrir y cargar la imagen con esa librería, que WeasyPrint ya
instala:

| `firma.png` | WeasyPrint | Pillow | Comprobación propia |
|---|---|---|---|
| Vacía, un texto o solo la cabecera | contrato sin firma, sin error | la rechaza | la rechaza |
| JPG o GIF con el nombre cambiado | la pinta | la rechaza | la rechaza |
| PNG cortado a la mitad, o con un byte cambiado | la pinta dañada, sin error | **la acepta** | la rechaza |
| PNG de 360 × 120, 4000 × 1000 y 600 × 1200, con y sin transparencia, con paleta, en grises de 1 a 8 bits | la pinta | la acepta | la acepta |
| PNG de 16 bits en color, o en grises con canal alfa | la pinta | la acepta | la acepta |
| PNG en grises de 16 bits, sin canal alfa | **una mancha negra, o nada si define un color transparente**; sin error | la acepta | la rechaza aparte |

Una imagen de más de 178.956.970 píxeles, por ejemplo de 20000 × 10000, pasa la comprobación propia, pero
Pillow se niega a abrirla y WeasyPrint compone el contrato sin ella, sin error. Lo encontró la revisión
adversarial de E3-H3.T2 (24/12/2026); con 13000 × 13000 sí la pinta.

Pillow acepta los dañados porque WeasyPrint, al importarse, activa para todo el proceso
`ImageFile.LOAD_TRUNCATED_IMAGES`.

*Dónde cae «Conformidad».* «Condiciones generales» empieza página, así que el número de entregables no
mueve el apartado dentro de la suya: de 1 a 10 entregables no se parte **ni quitando la regla de
salto**. Con una franja de altura creciente delante, sin la regla se parte en 6 de 20 posiciones, y con
ella, en ninguna.

*Tiempo.* De 0,3 a 0,5 s por contrato, la mayor con la firma de 4000 × 1000.

## Goals / Non-Goals

**Goals:**

- Que ningún contrato pueda salir sin firma, con una firma dañada o con una que el PDF pinta mal.
- Un solo aviso y un solo sitio que decide si se puede generar.
- Que los tests de maquetación fallen si se quita la regla que prueban.

**Non-Goals:**

- Volver a leer la firma sin reiniciar: la configuración se lee una vez, al arrancar (ADR-0009).
- Aceptar otros formatos o convertirlos: RF-33 y ADR-0009 fijan `firma.png`.
- Recortar márgenes en blanco de la imagen o ampliar una firma pequeña.

## Decisions

### 1. Una comprobación propia del PNG, con la biblioteca estándar

`configuration/png.py`, con `is_complete_png(content: bytes) -> bool`. Recorre el fichero entero: la
marca inicial; cada bloque, con su longitud y su suma de control (`zlib.crc32`); que el primero sea
`IHDR`, con ancho y alto mayores que cero, una combinación de tipo de color y profundidad que exista y
compresión, filtro y entrelazado conocidos; que una imagen con paleta traiga su `PLTE`; que los datos de `IDAT`
se descompriman hasta su final y den, al menos, para todos los píxeles de la cabecera (contando el
entrelazado), y que haya un `IEND`. Lo que venga detrás de `IEND` no importa, ni los datos que sobren.

Lo de la combinación, la paleta y el número de datos salió de la revisión adversarial de E3-H3.T1
(24/12/2026): un PNG con los bloques bien cerrados, pero sin filas o con un formato imposible, se aceptaba, y
el PDF saldría con la firma a medias o sin ella.

En el mismo módulo, `is_too_large_png(content: bytes) -> bool` dice si un PNG completo tiene en su `IHDR`
más de 178.956.970 píxeles, el doble de `PIL.Image.MAX_IMAGE_PIXELS`, a partir del cual Pillow no abre la
imagen. El número va escrito en el módulo, que no importa Pillow, y un test comprueba que sigue siendo el de
la librería. Se mira antes que los grises de 16 bits: guardarla en 8 bits no la arreglaría.

- **Alternativa:** quitar o subir el límite de Pillow. Protege de imágenes que agotan la memoria, y afectaría a
  todo el proceso.
- **Alternativa:** que la generación falle al ver que la imagen no se ha cargado. El diseñador se enteraría al
  generar y no al arrancar, sin saber qué arreglar.

En el mismo módulo, `is_16_bit_grayscale(content: bytes) -> bool` dice si un PNG completo tiene en su
`IHDR` profundidad 16 y tipo de color 0, la única variante que WeasyPrint 70.0 pinta mal. Va aparte porque
ese fichero sí es un PNG válido, y el aviso tiene que decir otra cosa.

- **Alternativa:** Pillow. Acepta los PNG cortados en cuanto se importa WeasyPrint, o sea, siempre en la
  aplicación, y en un test que no lo importe parecería funcionar. Además habría que declararla como
  dependencia directa. Descartada.
- **Alternativa:** mirar si WeasyPrint pinta la imagen. Pinta también las dañadas.
- **Alternativa:** rechazar todos los PNG de 16 bits. Los demás salen bien, y se rechazarían firmas buenas.
- **Alternativa:** convertir a 8 bits la firma en grises de 16. Es más código para un caso raro que el
  diseñador arregla guardando la imagen otra vez.

### 2. `Designer.signature` es la firma o lo que le pasa

`signature: bytes | SignatureProblem`, con `SignatureProblem` (`MISSING`, `INVALID`,
`TOO_LARGE`, `SIXTEEN_BIT_GRAYSCALE`), un `Enum` en `domain/designer.py`. Así no puede haber a la vez una firma y un
problema, y quien la use tiene que distinguirlos. `Designer.contract_obstacles()` lo traduce a un
`ContractObstacle`, con cuatro motivos nuevos en `ObstacleReason`: `MISSING_SIGNATURE`, `INVALID_SIGNATURE`,
`TOO_LARGE_SIGNATURE` y `SIXTEEN_BIT_GRAYSCALE_SIGNATURE`.

El cargador pone el que toque y añade el aviso del arranque. El de la firma que falta, que hoy dice «hasta
que la añadas», pasa a decir también que hay que reiniciar, como los tres nuevos. Un `firma.png` que no se
puede leer (permisos, un directorio) sigue impidiendo arrancar.

- **Alternativa:** que una firma no válida impida arrancar, como un error en un TOML. El ticket pide lo
  contrario, y sin firma se puede hacer todo menos generar.

### 3. `OpenJobs` junta los dos obstáculos

`OpenJobs` recibe el `Designer` en el constructor. `contract_obstacles(job)` da los del encargo y, detrás,
los del diseñador: la firma no está en la página, así que va la última. `generate_contract` usa esa misma
lista y lanza `ContractNotReadyError` con todos antes de componer nada. La fecha se pide al reloj una sola
vez. Un encargo bloqueado sigue dando `JobLockedError`, aunque además falte la firma.

`ContractGeneration` solo gana cuatro frases, y el aviso se pone al día como con los demás motivos:

- «Falta tu firma, «firma.png», en tu directorio de configuración. Después de ponerla, reinicia la
  herramienta.»
- «Tu firma, «firma.png», no es una imagen PNG válida. Después de cambiarla, reinicia la herramienta.»
- «Tu firma, «firma.png», es demasiado grande. Redúcela y reinicia la herramienta.»
- «Tu firma, «firma.png», está en grises de 16 bits y no saldría bien en el PDF. Guárdala en 8 bits y
  reinicia la herramienta.»

- **Alternativa:** comprobar la firma en la interfaz. `OpenJobs` podría generar un contrato sin firmar, y
  habría dos sitios que deciden.
- **Alternativa:** pasar la firma a `Job.contract_obstacles`. El encargo no necesita saber del diseñador.

### 4. La firma llega a WeasyPrint por una dirección propia

La plantilla lleva `<img src="signature.png">`, y el lector de recursos del módulo responde a esa única
dirección con los `bytes` del `Designer`, sin escribir nada en disco. Si el `Designer` no tiene firma, no
responde, y la generación falla en vez de dejar un hueco: es la segunda barrera, detrás de la decisión 3.

- **Alternativa:** una dirección `data:` en el HTML. Obligaría a permitir ese protocolo, que hoy un test
  comprueba que se rechaza.

### 5. La firma, encima del nombre, en un hueco de 2,5 cm

Los dos nombres llevan encima un hueco de la misma altura, como en el contrato actual: en el del
diseñador va la firma, pegada a su nombre, y el del cliente queda vacío para que firme. La imagen lleva
`max-width: 7.5cm` y `max-height: 2.5cm`, sin ancho ni alto fijos: se reduce con sus proporciones y nunca
se amplía. Medido: 7,5 × 2,5 cm la de 360 × 120, 7,5 × 1,9 la de 4000 × 1000 y 1,25 × 2,5 la de
600 × 1200. Como el hueco es fijo, la altura del apartado no depende de la firma.

Se sigue maquetando con `div` y `display: table`, sin una `<table>`: los tests de E3-H2 leen la del
presupuesto, que así es la única.

### 6. «Conformidad» en una `<section>` que no se parte

El título, el texto y las firmas van en una `<section>` con `break-inside: avoid`. No hace falta nada más:
el apartado mide mucho menos que una página.

### 7. Cómo se prueba

- **Qué firma sale y dónde.** Los tests sacan del PDF sin comprimir, o del documento maquetado, la imagen
  del apartado, y con `Page.anchors`, su caja: está en la mitad del diseñador, encima de su nombre y sin
  solaparse con ningún texto. La firma propia de prueba se distingue de la de ejemplo por sus
  proporciones y su contenido.
- **Proporciones y tamaño.** La caja de cada uno de los tres tamaños conserva su proporción y no pasa del
  hueco.
- **No se parte.** De 1 a 10 entregables, como pide CA-7, y además con la franja que mueve los saltos, que
  es lo único que lo provoca. El control quita la regla con la franja y tiene que detectar apartados
  partidos: el que sugiere el ticket, quitar la regla con 1 a 10 entregables, no fallaría nunca.
- **Contrato completo (ADR-0023).** De 1 a 10 entregables con notas de 140 caracteres, toda la
  documentación y nombres largos, todas las comprobaciones a la vez: márgenes, títulos, presupuesto y
  «Conformidad».
- **Tiempo.** Se mide a mano, con cronómetro, como dicen RNF-5 y ADR-0010: no hay un test automático.
- Las firmas de prueba se generan en los tests; no se añade ninguna imagen al repositorio.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

Las 1 y 2 aplican ADR-0009 (una firma que no se puede usar se trata como una que falta: arranca, no genera
y lo explica); la 3, ADR-0003 y ADR-0016; las 4 a 7, ADR-0023 y ADR-0010. Ninguna toca datos guardados,
el formato de los ficheros del diseñador ni las dependencias, ni fija una regla para otras historias:
ninguna pide un ADR ni un patrón nuevo en la guía de interfaz.

### Criterios, scenarios y tests

Los scenarios son de `contracts`, salvo donde se dice otra cosa.

| Criterio | Scenario | Test | Cierra |
|---|---|---|---|
| CA-1 | «El contrato sale firmado sin configurar nada» | integración; interfaz | T2 |
| CA-2 | «Con datos propios, sale la firma propia» | integración; interfaz | T2 |
| CA-3 | «Con datos propios sin firma no se genera el contrato» | dominio; integración; interfaz | T1 |
| CA-4 | «Con una firma que no es un PNG válido no se genera el contrato» y, de `configuration`, «Firma que no es un PNG válido» y «Firma válida de cualquier tamaño» | integración; interfaz | T1 |
| Sin CA: salió de la revisión adversarial de T2 (24/12/2026) | «Con una firma demasiado grande no se genera el contrato» y, de `configuration`, «Firma demasiado grande» | dominio; integración; interfaz | T2 |
| Sin CA: lo pidió el usuario al revisar el propose (23/12/2026) | «Con una firma en grises de 16 bits no se genera el contrato» y, de `configuration`, «Firma en grises de 16 bits» | dominio; integración; interfaz | T1 |
| CA-5 | «Lo que falta en el encargo y lo que falla en la firma se dicen a la vez» y «Completar el encargo no quita el aviso de la firma» | integración; interfaz | T1 |
| CA-6 | «Una firma de cualquier tamaño cabe sin deformarse» | integración; revisión visual | T2 |
| CA-7 | Los dos de «El apartado «Conformidad» está en una sola página» | integración; revisión visual | T2 |
| CA-8 | «El contrato de un encargo grande está listo a tiempo» | medición manual | T3 |

## Risks / Trade-offs

- [Una versión posterior de WeasyPrint podría pintar bien los grises de 16 bits, y se seguirían rechazando]
  → Aceptado: el aviso dice cómo arreglarlo, y la regla está en una sola función.
- [Una suma de control mal en un bloque accesorio rechaza una firma que se vería bien] → Aceptado: el
  aviso lo explica y se arregla guardando la imagen otra vez.
- [Varios tests usan como firma un texto o `None`] → Se cambian en la tarea que lo hace fallar, por una
  firma generada en los tests.
- [E3-H1 y E3-H2 siguen abiertas y tocan la plantilla, `OpenJobs` y `ContractGeneration`] → Su código se
  trae con un merge antes de empezar el ticket que lo necesita.
