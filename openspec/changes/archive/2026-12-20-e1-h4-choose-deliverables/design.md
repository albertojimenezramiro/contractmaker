# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job` es el agregado: sus datos solo cambian con métodos que comprueban el bloqueo.
  `OpenJobs` da a todas las pestañas la misma instancia y la guarda entera (ADR-0016).
- Cada guardado es hoy una sola sentencia SQL, atómica por sí misma. `transaction()`, en
  `persistence/migrations.py`, solo la usan las migraciones.
- `JobDataForm` contiene el aviso de «no guardado», su reintento y el patrón de guardar un
  campo al salir de él.
- `DeliverableType` y su carga con validación ya existen, pero ninguna página recibe el
  catálogo.
- El `README.md` (§3) ya describe el modelo lógico de `Deliverable`, con `id` propio,
  referencia al encargo y copia de los textos.

Para lo que no tenía patrón se hizo una prueba aparte (19/12/2026, SQLite de la imagen de
tests, NiceGUI 4.1.0 y Google Chrome sin interfaz), que no se conserva:

| Qué se probó | Resultado |
|---|---|
| Guardar en varias sentencias sin permiso de escritura en el directorio | Falla en la primera escritura; al deshacer, queda lo anterior entero |
| Un `COMMIT` que falla (base de datos ocupada) | La transacción **sigue abierta**: hay que deshacerla, o el guardado siguiente falla al empezar |
| Disco lleno a mitad de la transacción | SQLite ya la ha deshecho: otro `ROLLBACK` daría un error que taparía el original |
| `maxlength=140` en el campo | Escribiendo 145 caracteres o insertando 200 de golpe, se queda en 140 |
| Pulsar «Quitar» con un clic instantáneo nada más escribir en otro campo | El clic llega al servidor **antes** que el `blur` del campo, con el texto ya actualizado |
| Un aviso con `sticky top-0` | Sigue en el borde superior al desplazar la página |

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E1-H4 tenga su scenario y su test (tabla al final).
- Que E1-H5 pueda reutilizar el aviso de la página y la forma de añadir del catálogo.

**Non-Goals:**

- Órdenes habituales y horas (E2). El total de un encargo con entregables sigue en 0,00 €,
  y la spec `calculations` lo dice (AR-2 de la revisión adversarial de E1-H4.T1).
- Mostrar la descripción en los entregables ya añadidos: se ve al elegir el tipo.
- La página con «PDF generado» en solo lectura. Ningún encargo llega a ese estado hasta
  E3, y el dominio rechaza el cambio; queda apuntado en el README de E3.
- Repintar las demás pestañas cuando cambia un dato (ADR-0016).

## Decisions

### 1. `Deliverable`, dentro del agregado `Job`

`Deliverable` (`short_name`, `description`, `note`) va en `domain/job.py`, con atributos de
solo lectura. Solo cambia a través de `Job`, que comprueba antes el bloqueo:

- `add_deliverable(deliverable_type) -> Deliverable` copia los dos textos y lo pone al final;
- `set_deliverable_note(deliverable, note)` quita los espacios de los extremos y rechaza
  más de `NOTE_MAX_LENGTH` (140) caracteres con `NoteTooLongError`;
- `remove_deliverable(deliverable)`;
- `deliverables` da una tupla, en orden.

Dos entregables iguales se distinguen por ser objetos distintos, no por sus datos:
`Deliverable` se compara por identidad. Basta, porque todas las pestañas comparten la misma
instancia del encargo. Anotar o quitar uno que ya no está lanza `UnknownDeliverableError`.

Los entregables ya guardados no entran con `add_deliverable`, que pide un tipo del catálogo
y rechaza un encargo con «PDF generado». `Job` los recibe en su constructor, como sus demás
datos, y `Deliverable`, su nota, con las mismas reglas que al anotarlo. Así, un encargo
bloqueado se carga con sus entregables sin saltarse el bloqueo (AR-1 de la revisión
adversarial de E1-H4.T1).

- **Alternativa:** señalarlos por su posición. Al quitar uno en otra pestaña, la posición
  pasa a ser de otro y se anotaría el que no es.
- **Alternativa:** un id en el dominio. No lo pide nada, y obligaría a generarlo sin
  reutilizar el de uno quitado.

### 2. La tabla de entregables

La migración 3 crea `deliverables` como en el modelo del `README.md`: `id INTEGER PRIMARY
KEY`, `contract_number` con referencia a `jobs` e índice, y `short_name`, `description` y
`note` como texto no nulo (sin nota, vacío, como el cliente). El `id` no sale de la
persistencia.

Guardar un encargo es una transacción: se escribe su fila, se borran sus entregables y se
insertan los actuales en orden. Los `id` crecen al insertar, así que leer por `id` devuelve
el orden. ADR-0016 ya decidió guardar el encargo entero sin seguir qué ha cambiado. La
lista lee todos los entregables en una sola consulta, no en una por encargo.

- **Alternativa:** actualizar solo el entregable que cambia. Menos escritura, que a esta
  escala no se nota, a cambio de seguir los cambios.

### 3. Una transacción que se recupera de cualquier fallo

`transaction()` pasa a `persistence/transaction.py`, para los repositorios y las
migraciones, y cambia en dos cosas que la prueba mostró: el `COMMIT` va dentro del `try`, y
solo deshace si la transacción sigue abierta (`in_transaction`). Los fallos se traducen a
`JobNotSavedError` con la regla que ya existe (ADR-0018).

### 4. Un solo aviso para la página: `JobSaver`

`JobSaver` (`ui/job_saver.py`) recibe `OpenJobs` y el encargo, contiene el `Notice` y
ofrece `save()` y `retry()`, sacados de `JobDataForm` sin cambiar su comportamiento.
`JobPage` crea uno y lo pasa a `JobDataForm` y a `DeliverableList`. Como se guarda el
encargo entero, el primer guardado que vaya bien incluye lo pendiente de los dos y quita el
aviso. Va debajo de la cabecera de la página, con `sticky top-0` en el propio `JobSaver`,
que es hijo directo de la columna de la página: dentro de otro contenedor bajo, no se
quedaría a la vista.

Si falla, el encargo en memoria se queda con el cambio, como se decidió en E1-H3 (nota de
riesgo de E1-H3.T2): el entregable añadido se ve, y el quitado no.

- **Alternativa:** un aviso por sección. Uno seguiría a la vista cuando el otro ya lo ha
  guardado todo (descartada por el usuario el 19/12/2026).

### 5. Elegir y añadir: `DeliverablePicker`

Un `ui.select` «Tipo de entregable» con los nombres cortos en el orden del catálogo, la
descripción del elegido debajo y el botón secundario «Añadir entregable», deshabilitado
hasta elegir. Tras añadir, el tipo se queda elegido, para repetirlo con otra pulsación.
Recibe los tipos y una función a la que avisa; no conoce el encargo. Va debajo de la lista.

`setup()` pasa el `Catalog` a `JobPage`, que da a cada componente solo lo que usa.

- **Alternativas** descartadas por el usuario el 19/12/2026: añadir al elegir, y un diálogo
  con los 8 tipos.

### 6. La lista no se repinta: `DeliverableList`

`DeliverableList` (`ui/deliverable_list.py`) tiene el título «Entregables», una fila por
entregable (nombre corto, campo «Nota» y botón secundario «Quitar») y el `EmptyState`.
Después de cada acción compara sus filas con `job.deliverables`: borra las de los que ya no
están y añade al final las nuevas. **Las demás filas no se tocan.** Si se repintara la lista
entera al quitar uno, se perdería la nota recién escrita en otro, porque su `blur` llega
después del clic. Basta con añadir al final, porque los entregables no se reordenan.

La nota usa el patrón de guardar un campo de E1-H3 (solo lo que se ha cambiado en esa
página), que pasa de `JobDataForm` a `job_saver.py` para compartirlo, con
`maxlength=NOTE_MAX_LENGTH`. Al anotar o quitar un entregable que ya se había quitado en otra
pestaña, su fila desaparece y el encargo se guarda igualmente: si la otra pestaña no pudo
guardar, esta también avisa (AR-3 de la revisión adversarial de E1-H4.T5).

### 7. Catálogo de estados

- `JobSaver`: no guardado (sale de `JobDataForm`).
- `DeliverablePicker`: sin elegir, tipo elegido.
- `DeliverableList`: sin entregables, con entregables.
- `JobPage`: «con datos» pasa a tener entregables.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

Las decisiones 4 y 5 fijan reglas que seguirán las historias siguientes. El usuario aprobó
el 19/12/2026 llevarlas a la guía de interfaz (§5); entran con E1-H4.T4. La 2 y la 3 aplican
ADR-0016 (copia de los textos, encargo entero en una transacción, migración numerada) y el
modelo del `README.md`, sin cambiar ni ampliar ningún ADR. No hay dependencias nuevas.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Un entregable se añade eligiendo un tipo del catálogo» (`jobs`) | interfaz | E1-H4.T4 |
| CA-2 | «El mismo tipo se puede añadir varias veces» (`jobs`) | interfaz; dominio | E1-H4.T4 |
| CA-3 | «Cada entregable conserva su propia nota» (`jobs`) | interfaz, leyendo la base de datos | E1-H4.T5 |
| CA-4 | «Una nota vacía o de solo espacios cuenta como ninguna» (`jobs`) | interfaz, leyendo la base de datos | E1-H4.T5 |
| CA-5 | «La nota admite 140 caracteres, y ni uno más» (`jobs`) | dominio; en interfaz, el límite del campo; el carácter 141, a mano en el navegador | E1-H4.T5 |
| CA-6 | «Al quitar un entregable, solo se va ese» (`jobs`) | interfaz, leyendo la base de datos | E1-H4.T5 |
| CA-7 | «Se puede elegir entre los 8 tipos, cada uno con su descripción» (`jobs`) y «Los 8 tipos de entregable de la plantilla» (`configuration`) | interfaz; integración | E1-H4.T4 |
| CA-8 | «Los entregables aparecen en el orden en que se añaden» (`jobs`) | interfaz | E1-H4.T4 |
| CA-9 | «Cierre forzado después de anotar un entregable» (`job-storage`) | integración, con `SIGKILL`; que salir del campo guarda, en interfaz | E1-H4.T5 |
| CA-10 | «Si no se puede guardar un entregable, se avisa» (`jobs`) | interfaz | E1-H4.T4 |

## Risks / Trade-offs

- [Guardar a medias perdería entregables sin avisar] → Una transacción, con tests que
  fallan al insertar, al confirmar y con la transacción ya deshecha por SQLite, y que
  después vuelven a guardar.
- [El repositorio en memoria podría compartir los entregables con quien los guardó, y los
  tests pasarían sin guardar] → Los copia; un test común a los dos repositorios cambia una
  nota sin guardar y comprueba que no queda.
- [La lista de 500 encargos lee más datos] → Se mide con 10 entregables por encargo frente
  a RNF-6 y se anota en `docs/prd/mediciones-rnf.md`.
- [Los tests con `user` no ejecutan el navegador: no ven `maxlength`, el aviso pegado ni el
  orden entre `blur` y clic] → Se prueban los manejadores en los dos órdenes, y la
  verificación de cada ticket recorre esos casos en Chrome.
- [Los entregables creados antes de E2 no tienen órdenes habituales] → Queda apuntado en el
  README de E2.

## Migration Plan

Al arrancar, la base de datos pasa a la versión 3 después de copiarse junto a ella. Para
volver a una versión anterior de la herramienta hay que recuperar esa copia, y se pierde lo
hecho después.
