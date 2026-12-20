# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job` es el agregado: sus entregables solo cambian con métodos que comprueban el
  bloqueo, y los ya guardados entran por el constructor.
- Guardar un encargo es una transacción que borra sus entregables y los vuelve a insertar
  en orden. Hay dos lecturas, `get` y `list_jobs`, y `OpenJobs` se queda con los encargos
  que da la lista.
- `JobSaver` guarda el encargo entero y tiene el único aviso de la página.
- `RequiredDocument` es hoy el tipo del catálogo, solo con su descripción. El `README.md`
  (§3) usa el mismo nombre para el documento del encargo y deja a este cambio cómo
  distinguirlos.
- Un tipo de documentación no tiene código ni nombre corto: lo único que lo distingue es
  su descripción.
- En NiceGUI 4.1.0, dar un valor a una casilla desde el servidor llama a su `on_change`
  igual que si la pulsara el diseñador (comprobado en el código de la imagen de tests,
  20/12/2026).

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E1-H5 tenga su scenario y su test (tabla al final).
- Que E3 reciba la documentación del encargo ya ordenada y con su texto.

**Non-Goals:**

- La página con «PDF generado» en solo lectura. Ningún encargo llega a ese estado hasta
  E3, y el dominio rechaza el cambio; queda apuntado en el README de E3.
- Repintar las demás pestañas cuando cambia un dato (ADR-0016).
- Reconocer que un texto corregido en el catálogo es «el mismo» tipo: cuenta como otro.

## Decisions

### 1. Dos nombres: `RequiredDocumentType` y `RequiredDocument`

Como `DeliverableType` y `Deliverable`:

- `RequiredDocumentType`, en `domain/catalog.py`, es el tipo del catálogo: `description` y
  `position`, que pone quien carga el catálogo, desde 1. El campo de `Catalog` pasa a
  `required_document_types`.
- `RequiredDocument`, en `domain/job.py`, es el documento que pide un encargo:
  `description` y `catalog_position`, copiados al añadirlo. `Job.required_documents` los da.

El glosario conserva `RequiredDocument` y `required_documents`, y añade los del tipo.

- **Alternativa:** una sola clase para los dos. Mezcla lo que cambia con el fichero y lo
  que queda fijado en el encargo (RF-39).

### 2. La documentación, dentro del agregado `Job`

`RequiredDocument` es una `@dataclass(frozen=True)`: no tiene nota ni nada que cambie, así
que, a diferencia de `Deliverable`, se compara por sus datos. `Job` hace cumplir las reglas,
después de comprobar el bloqueo:

- `add_required_document(document_type)` copia descripción y posición, y lanza
  `DuplicateRequiredDocumentError` si el encargo ya pide esa descripción;
- `remove_required_document(description)` lanza `UnknownRequiredDocumentError` si no la pide;
- `required_documents` da una tupla ordenada por `catalog_position`. Con la misma posición,
  que solo se da si el catálogo cambió entre dos añadidos, va antes el que se añadió antes.

Los ya guardados entran por el constructor, también con «PDF generado».

- **Alternativa:** ordenar al mostrar, con el catálogo actual. Cambiaría un encargo ya
  preparado, y un documento borrado del catálogo no tendría sitio (RF-12, RF-39).

### 3. La tabla `required_documents`

La migración 4 la crea como en el modelo del `README.md`: `id INTEGER PRIMARY KEY`,
`contract_number` con referencia a `jobs`, `description` como texto no nulo y
`catalog_position` como entero no nulo, con `UNIQUE (contract_number, description)`. Ese
índice sirve también para buscar por encargo, así que no hace falta otro.

Se guarda como los entregables: en la misma transacción se borran y se insertan en el orden
de `required_documents`, y se leen por `id`, que conserva también el desempate. `list_jobs`
los lee en una sola consulta más. El repositorio en memoria los copia.

- **Alternativa:** guardar los textos en una columna de `jobs`, como JSON. Se aparta del
  modelo y no deja que la base de datos impida los repetidos.

### 4. Una descripción repetida no es válida en el catálogo

El cargador la rechaza con los demás errores de configuración: «el tipo de documentación
n.º 3 repite la descripción del n.º 1». Señala los tipos por su número, como los demás
mensajes de documentación, porque la descripción es demasiado larga para un mensaje. Las
descripciones vacías ya tienen su propio error y no cuentan como repetidas.

Se compara el texto tal cual, como los nombres cortos de los entregables: dos descripciones
que solo cambian en los espacios cuentan como distintas (aceptado por el usuario el
20/12/2026, AR-1 de E1-H5.T3).

### 5. Una casilla por tipo: `RequiredDocumentList`

`RequiredDocumentList` (`ui/required_document_list.py`) recibe el encargo, los tipos del
catálogo y el `JobSaver`. Tiene el título «Documentación requerida», el `EmptyState` si el
encargo no pide nada y una casilla por fila, con la descripción entera como etiqueta. Va en
`JobPage` después de los entregables.

Las filas son los documentos del encargo más los tipos del catálogo que no pide, ordenados
por posición; con la misma, antes los del encargo. Así se ven también los que ya no están
en el catálogo.

Al marcar o desmarcar:

1. se añade o se quita en el encargo. Si otra pestaña ya lo había hecho, el error del
   dominio se ignora, porque el encargo ya está como quiere el diseñador;
2. todas las casillas se ponen como está el encargo, lo que recoge también lo cambiado en
   otra pestaña, y se borra la fila de un documento quitado que ya no está en el catálogo;
3. se guarda siempre, aunque el paso 1 no cambiara nada: si la otra pestaña no pudo
   guardar, esta también avisa (como en E1-H4, AR-3).

En el paso 2, poner una casilla desde el servidor vuelve a llamar al manejador: el
componente lo ignora mientras se está poniendo al día. Las filas que siguen no se
repintan, para no perder el foco del teclado.

Por lo mismo, tampoco se recolocan: si el catálogo se ha reordenado y el diseñador desmarca
un documento y lo vuelve a marcar, el encargo lo guarda con su posición nueva y la fila se
queda donde estaba hasta que se vuelve a abrir la página (aceptado por el usuario el
20/12/2026, AR-1 de E1-H5.T4).

- **Alternativa:** lista y desplegable, como los entregables. Más clics, opciones de 248
  caracteres y un tipo que se queda elegido para repetirlo, que aquí no se puede
  (descartada por el usuario el 20/12/2026).

### 6. Catálogo de estados

- `RequiredDocumentList`: sin documentación, con documentación, documento que ya no está en
  el catálogo.
- `JobPage`: «con datos» pasa a pedir documentación.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

La 5 fija un patrón que pueden seguir otras pantallas: el usuario lo aprobó el 20/12/2026 y
entra en la guía de interfaz (§5) con E1-H5.T4. La 3 aplica ADR-0016 (copia de los textos,
encargo entero en una transacción, migración numerada) y el modelo del `README.md`, sin
cambiar ni ampliar ningún ADR. La 4 añade una validación a las de ADR-0009 sin cambiar el
formato del fichero. No hay dependencias nuevas. No hace falta ningún ADR.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Un tipo de documentación se añade desde el catálogo» (`jobs`) | interfaz, leyendo la base de datos | E1-H5.T4 |
| CA-2 | «Un tipo ya añadido no se puede añadir otra vez» (`jobs`) | interfaz; dominio | E1-H5.T4 |
| CA-3 | «Un tipo quitado deja de aparecer en el encargo» (`jobs`) | interfaz, leyendo la base de datos | E1-H5.T4 |
| CA-4 | «Un tipo quitado se puede volver a añadir» (`jobs`) | interfaz, leyendo la base de datos | E1-H5.T4 |
| CA-5 | «La documentación aparece en el orden del catálogo» (`jobs`) | interfaz, leyendo la base de datos; dominio | E1-H5.T4 |
| CA-6 | «El catálogo tiene los 6 tipos de documentación desde el primer arranque» (`jobs`) y «Los 6 tipos de documentación de la plantilla» (`configuration`) | interfaz; integración | E1-H5.T4 |
| CA-7 | «Las descripciones se ven enteras» (`jobs`) | interfaz, el texto entero; que no se recorta, a mano en el navegador | E1-H5.T4 |
| CA-8 | «Cierre forzado después de añadir un documento» (`job-storage`) | integración, con `SIGKILL`; que marcar guarda, en interfaz | E1-H5.T4 |
| CA-9 | «Si no se puede guardar un documento, se avisa» (`jobs`) | interfaz | E1-H5.T4 |

## Risks / Trade-offs

- [Si la lista de encargos no leyera la documentación, el encargo se abriría sin ella y el
  guardado siguiente la borraría sin avisar] → Los tests comunes a los dos repositorios
  comprueban `get` y `list_jobs`.
- [El orden podría salir del catálogo actual sin que se notara mientras no cambie] → Tests
  con un catálogo reordenado, con un tipo borrado y con dos documentos en la misma posición.
- [Desmarcar por error un documento que ya no está en el catálogo pierde su texto] → Se
  acepta: solo se añade lo que tiene el catálogo, y la guía solo pide confirmación cuando se
  pierden horas.
- [Un catálogo propio con una descripción repetida deja de arrancar] → El mensaje dice el
  fichero y los dos números.
- [Los tests con `user` no ejecutan el navegador: no ven si un texto largo se recorta ni si
  se usa con el teclado] → Se comprueba en Chrome a 1366 × 768 en la verificación de
  E1-H5.T4.
- [La lista de 500 encargos lee más datos] → Se mide con 10 entregables y 6 documentos por
  encargo frente a RNF-6 y se anota en `docs/prd/mediciones-rnf.md`.

## Migration Plan

Al arrancar, la base de datos pasa a la versión 4 después de copiarse junto a ella. Para
volver a una versión anterior de la herramienta hay que recuperar esa copia, y se pierde lo
hecho después.
