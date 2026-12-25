# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el resto:

- `Job.reopen()` devuelve un encargo a «en preparación» sin tocar `last_pdf`; nadie lo llama fuera de los
  tests. `Job.mark_pdf_generated(pdf)` lo vuelve a bloquear.
- `OpenJobs` comparte una sola instancia de cada encargo entre las pestañas y cuenta sus cambios
  (`changes_of`), con lo que una página sabe si está atrasada (ADR-0016).
- `JobPage` se vuelve a pintar entera según `job.is_locked`. El aviso del bloqueo es un `Notice` en un
  contenedor fijo al desplazarse.
- `OpenJobs.generate_contract` y `ContractFolder` ya sustituyen el PDF y borran el que tenía otro nombre
  (ADR-0023).
- La guía de interfaz (§5) ya fija el texto del aviso, su botón principal y que no se pide confirmación.

## Goals / Non-Goals

**Goals:**

- Que un encargo nunca quede editable en pantalla y bloqueado en disco.
- Cambiar el menor código de producción posible: lo que E3 ya hace se comprueba, no se reescribe.

**Non-Goals:**

- Avisar a las otras ventanas sin que hagan nada.
- Conservar los PDF anteriores ni cambiar el orden de las escrituras de ADR-0023.

## Decisions

### 1. `OpenJobs.reopen(job)`, con vuelta atrás si no se guarda

Si el encargo no está bloqueado, no hace nada: es el caso de la ventana atrasada, y no es un error. Si lo
está, guarda `previous = job.last_pdf`, llama a `job.reopen()`, guarda y, ante cualquier excepción
(`BaseException`, como en `generate_contract`), llama a `job.mark_pdf_generated(previous)` y la relanza. Si va
bien, cuenta un cambio, así que las páginas pintadas antes quedan atrasadas. No cede el control, de modo que
ninguna otra pestaña ve el estado intermedio.

- **Alternativa:** `reopen()` seguido de `OpenJobs.save`. `save` deja el cambio en el encargo compartido aunque
  falle, que es justo lo que no puede pasar aquí.
- **Alternativa:** un método nuevo en el dominio para deshacer. `mark_pdf_generated(previous)` ya deja el
  encargo como estaba.

### 2. `Notice` admite un botón

`Notice` gana dos parámetros opcionales, el texto del botón y lo que hace, y pone el botón principal en la
ranura de acciones de su franja. Los demás avisos no cambian.

- **Alternativa:** el botón debajo de la franja. La guía dice que el aviso lo lleva.
- **Alternativa:** un botón plano en el color del texto. La guía pide el principal, y el plano es el
  secundario.

### 3. Un componente para el aviso del bloqueo

`PdfGeneratedNotice`, en `ui/pdf_generated_notice.py`: el aviso con su botón y, debajo, el `Notice`
`negative` si no se ha podido guardar. Es hijo directo de la página y se queda a la vista al desplazarse,
como `JobSaver`. Recibe `OpenJobs`, el encargo y `on_reopened`, que vuelve a pintar la página. El botón solo
atiende el primer clic de un doble clic, como «Generar contrato».

- **Alternativa:** dejarlo en `JobPage`. Mezclaría pintar la página con una operación que puede fallar y tiene
  su propio estado en el catálogo.

### 4. Cómo se prueba

- **El fallo al guardar** se mira en la página, en otra ventana y con un repositorio nuevo.
- **Reiniciar con otros ficheros** (CA-11 a CA-13): el test deja guardado el encargo con su PDF antes de que
  arranque la aplicación, y arranca con su propio directorio de configuración. En CA-11 comprueba además que
  un encargo nuevo sí toma los 25 €/h: si el catálogo cambiado no se cargara, el test pasaría sin probar nada.
- **Borrar la 140-110** (CA-12) obliga a quitarla también de las `ordenes_habituales` de todos los tipos, o la
  herramienta no arranca.
- **El directorio de salida** se compara entero, nombres y contenido, no solo si está el fichero nuevo.
- **T2 y T3 no añaden código:** sus tests nacen en verde. Cada uno se ve fallar con un cambio temporal en el
  código que prueba, que no se confirma.
- **Con E3-H3:** un directorio de configuración propio necesita una `firma.png` válida para generar, así que
  los tests de CA-13 la incluyen ya.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

La 1 aplica ADR-0016 y ADR-0018; la 2 y la 3, la guía de interfaz (§5). Ninguna toca datos guardados, el
formato de los ficheros del diseñador ni las dependencias, ni fija una regla nueva para otras historias:
ninguna pide un ADR.

### Criterios, scenarios y tests

| Criterio | Scenario (capability) | Test | Cierra |
|---|---|---|---|
| CA-1 | «Un encargo con «PDF generado» vuelve…» (`jobs`) | integración; interfaz | T1 |
| CA-2 | «De vuelta en preparación se puede cambiar todo» (`jobs`) | interfaz | T1 |
| CA-3 | «El PDF anterior sigue ahí…» (`jobs`) | interfaz | T1 |
| CA-4 | «La vuelta a preparación se conserva…» (`jobs`) | integración, con `SIGKILL` | T1 |
| CA-5 | Los dos de «Aviso si no se puede poner en preparación» (`jobs`) | integración; interfaz | T1 |
| CA-6 | «El contrato nuevo lleva lo corregido…» (`contracts`) | interfaz | T2 |
| CA-7 | «Se puede generar de nuevo sin haber cambiado nada» (`contracts`) | interfaz | T2 |
| CA-8 | «Queda solo el último PDF» (`contracts`) | interfaz | T2 |
| CA-9 | «Que falte el PDF anterior no impide generar» (`contracts`) | interfaz | T2 |
| CA-10 | «Si no se puede generar, se conservan…» (`contracts`) | interfaz | T2 |
| CA-11 | «Cambiar una tarifa en el catálogo…» (`contracts`) | interfaz | T3 |
| CA-12 | «Lo borrado del catálogo sigue…» (`contracts`) | interfaz | T3 |
| CA-13 | «El contrato nuevo lleva el IBAN nuevo» (`contracts`) | interfaz | T3 |
| CA-14 | «Poner en preparación desde una ventana atrasada» (`jobs`) | integración; interfaz | T1 |

## Risks / Trade-offs

- [Si el PDF nuevo se escribe pero el encargo no se puede guardar, el anterior ya se ha sustituido o borrado]
  → Aceptado en ADR-0023: se arregla generando otra vez. Por eso la spec solo promete conservar el anterior
  cuando algo del encargo impide generar o no se puede escribir en el directorio de salida.
- [Un campo que siga en solo lectura no da ningún error] → El test de CA-2 los recorre todos.
- [El botón principal sobre la franja ocre destaca poco] → Se revisa a la vista (C-UI-6); si no vale, se para
  y se pregunta, porque cambia la guía.
- [La prueba de teclado de `tests/browser` pulsa la barra espaciadora donde lleva el tabulador, y el botón
  nuevo reabriría el encargo] → Esa prueba se salta el botón y comprueba que es el único de la página.
- [Una ventana atrasada reabre un encargo que otra ya había corregido y vuelto a generar, sin haber visto lo
  nuevo] → Aceptado: la página se vuelve a pintar con los datos actuales antes de poder cambiar nada, y el
  PDF no cambia hasta generar.
- [E3-H3 toca a la vez `open_jobs.py`, el catálogo de estados y la guía] → Se trae `main` con un merge cuando
  se fusione; los cambios son en partes distintas.
