# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job.contract_number` es un `int` de 8 cifras. Lo usan como clave `OpenJobs` (un
  diccionario de encargos abiertos), los dos repositorios (`get`, `add`, `save`,
  `last_contract_number`) y la tabla de `JobList` (`row_key="contract_number"`).
- La regla del RF-2 está en `next_contract_number(last, year)` de
  `domain/calculation.py`, con `FIRST_SEQUENCE_NUMBER = 25`. ADR-0012 hace de ese módulo
  el único que redondea, pero no dice nada del número de contrato: puede salir de él.
- El repositorio SQLite guarda el número en `contract_number INTEGER PRIMARY KEY` y busca
  el último correlativo con `ORDER BY contract_number % 10000`.
- La definición de terminado de una refactorización (N-REF-1) no deja cambiar las
  aserciones de los tests.

## Goals / Non-Goals

**Goals:**

- Un solo sitio en el dominio que sabe cómo está hecho el número de contrato.
- Ningún `int` con el número dentro del dominio, de la aplicación ni de los contratos del
  repositorio.

**Non-Goals:**

- Cambiar el esquema de la base de datos o cómo se ve el número en la interfaz.
- Las otras refactorizaciones vistas con el criterio «Clases y funciones»: `job.total()`
  espera a E2; un tipo para el IBAN, a E3; el cargador de la configuración se queda
  como está.

## Decisions

### D1. Una `dataclass` inmutable con año y correlativo, no una subclase de `int`

`ContractNumber` es `@dataclass(frozen=True, order=True)` con `year` y `sequence`. Al
ser inmutable, sirve de clave de diccionario; el orden por año y correlativo es el mismo
que el del entero de 8 cifras, así que ordenar encargos no cambia.

- *Subclase de `int`:* no obligaría a tocar ninguna aserción, pero va contra
  «composición antes que herencia» y deja sumar, restar y comparar con enteros: el
  número seguiría pudiendo usarse como un entero cualquiera.
- *`NewType("ContractNumber", int)`:* solo existe para el comprobador de tipos; no
  reúne la regla en ningún sitio.

### D2. La regla del número siguiente es del objeto

`ContractNumber.following(last, year)` da el número de un encargo nuevo: el correlativo
25 si `last` es `None`, y si no el de `last` más uno, con el año que se le pasa. El año
lo sigue decidiendo `OpenJobs` con el reloj inyectado y `contract_date` (C-DOM-3), porque
el objeto no sabe qué hora es. `next_contract_number` y `FIRST_SEQUENCE_NUMBER` salen de
`calculation.py`, y la constante pasa a `domain/contract_number.py`.

- *Dejar la función en `calculation.py` y que devuelva un `ContractNumber`:* mantiene la
  regla fuera del concepto al que pertenece, que es lo que el criterio quiere evitar.

### D3. El objeto protege su invariante

El año y el correlativo tienen 4 cifras (RF-2): el constructor rechaza con `ValueError`
un año fuera de 1000–9999 o un correlativo fuera de 1–9999. El mensaje va en inglés:
es un error de programación, no un mensaje para el diseñador. Por eso `following` falla
detrás del correlativo 9999, en vez de dar el 20270000 como hoy. Es el único cambio de
comportamiento, acordado con el usuario. No es una regla del producto (el PRD no dice qué
pasa entonces) y no entra en las specs.

### D4. El entero solo existe en los bordes

- `int(number)` da el entero de 8 cifras y `ContractNumber.from_int(value)` lo vuelve a
  partir; `from_int` pasa por el mismo constructor, así que también valida.
- `str(number)` da las 8 cifras, «20260025»: el aviso «Encargo 20260025 creado» no
  cambia.
- Los repositorios convierten al escribir y al leer. La fila de la tabla de `JobList`
  lleva `int(job.contract_number)`, porque NiceGUI envía las filas al navegador como JSON
  y el orden y la clave de la tabla no deben cambiar.

### D5. El SQL de SQLite sigue sabiendo que el correlativo son las 4 últimas cifras

`last_contract_number` sigue con `ORDER BY contract_number % 10000`, con un comentario
que remite a `ContractNumber`. Es la traducción de la persistencia: la base de datos
guarda el entero.

- *Leer todos los números y elegir en Python:* quita el `% 10000`, pero lee la tabla
  entera cada vez que se crea un encargo.
- *Una columna con el correlativo:* exige una migración (C-DAT-1) solo para esto.

### D6. Excepción a N-REF-1: reescritura mecánica del valor esperado

Con el usuario se acordó que las aserciones que comparan con el número cambien solo la
forma del valor esperado: `20260025` pasa a `ContractNumber(2026, 25)`, el mismo número.
No se cambia nada más de una aserción, ni se borra ninguna. Los casos de
`test_next_contract_number` se mueven a `tests/domain/test_contract_number.py` con los
mismos valores. Los tests nuevos son los del invariante (D3) y los de la conversión de
ida y vuelta al entero (D4). La revisión adversarial comprueba que cada aserción cambiada
conserva su número.

### D7. Sin ticket: convenciones

El cambio no sale del backlog. La rama es `refactor/contract-number`, un tipo que este
cambio añade a `CLAUDE.md`. Los commits van sin ámbito (`refactor: …`), y P-4 se cumple
con eso. La definición de terminado es la del proyecto, la de Refactorización (N-REF-1,
con la excepción de D6, y N-REF-2) y la de las capas Dominio, Aplicación, Persistencia e
Interfaz. Ningún componente de la interfaz cambia de estados (C-UI-5).

## Risks / Trade-offs

- [Un `ContractNumber` llega donde se espera un entero: `sqlite3` no lo sabe guardar, o
  NiceGUI no lo puede enviar como JSON] → Los tests de integración de los repositorios y
  los de `tests/ui` lo detectan; D4 dice dónde va el entero.
- [Una aserción reescrita cambia también el número y oculta un fallo] → Reescritura
  mecánica (D6), comprobada en la revisión adversarial.
- [Una base de datos con un número que `from_int` rechaza, por ejemplo un correlativo
  0] → Solo la escribe la herramienta, que nunca ha generado uno así. Si pasara, no
  fallaría solo ese encargo: la lista entera daría `ValueError`, en vez de mostrar un
  número equivocado.
- [Crear un encargo detrás del correlativo 9999] → `following` lanza `ValueError` (D3),
  que el formulario no captura: el diseñador no vería ningún aviso. Harían falta casi
  10 000 encargos; se acepta.
- [Diff grande en los tests] → Los commits separan el objeto nuevo, la regla y el cambio
  de tipo, para que cada uno se revise por sí mismo.
