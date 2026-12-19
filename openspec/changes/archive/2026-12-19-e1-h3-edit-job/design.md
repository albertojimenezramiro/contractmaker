# Design

## Context

El motivo está en `proposal.md`. Lo que hay hoy y condiciona el enfoque:

- `Job` ya tiene `set_client_name`, `set_project_name` y `set_start_date`, que quitan los
  espacios de los extremos, y no deja cambiar el número. `parse_date` y `format_date` ya
  interpretan y escriben «dd/mm/aaaa». **El dominio y la persistencia no cambian.**
- `OpenJobs.get` da a todas las pestañas la misma instancia de cada encargo, y
  `OpenJobs.save` guarda el encargo entero o lanza `JobNotSavedError` (ADR-0016,
  ADR-0018).
- La lista es un solo `ui.table` con las filas como datos (guía, «Tablas»). No hay
  ninguna página con parámetros.
- La guía de interfaz (§2, §4 y §5) ya fija la ruta `/encargo/{número}`, la fila y el
  número como enlace, el texto de un número que no existe, `PageHeader` y que al crear un
  encargo se abre su página.

Para lo que no tenía patrón se hizo una prueba aparte (19/12/2026, NiceGUI 4.1.0, Google
Chrome sin interfaz y la fixture `user`), que no se conserva:

| Qué se probó | Resultado |
|---|---|
| `rowClick` de `ui.table` | Llega al servidor con la fila; la fixture `user` lo puede disparar |
| Volver a `/` con un enlace normal nada más escribir | La lista salió con el dato antiguo en 3 de 5 intentos con un clic instantáneo, y en 0 de 5 con uno de 80 ms. El cambio llegó a guardarse, pero después de pintar la lista |
| Lo mismo, navegando desde el servidor | La lista salió bien en 13 de 13 |
| Elegir un día en el calendario | El texto del campo cambia, pero no llega ningún `blur` |
| `on_change` de `ui.date` | Salta también al escribir en el campo, porque los dos valores están enlazados; `update:model-value` solo salta al elegir en el calendario |
| Ir atrás con `history.back()` sin salir del campo | No hay `blur`, y lo escrito en ese campo se pierde |

## Goals / Non-Goals

**Goals:**

- Que cada criterio de E1-H3 tenga su scenario y su test (tabla al final).
- Que el guardado de un campo sea un patrón que E1-H4, E1-H5 y E2 puedan seguir.

**Non-Goals:**

- La página de un encargo con «PDF generado» (E5). Hasta E3 no se puede generar ningún
  PDF, así que ningún encargo llega a ese estado desde la herramienta. Si alguno lo
  tuviera, el dominio rechazaría el cambio (`JobLockedError`).
- Repintar las demás pestañas cuando cambia un dato (ADR-0016 lo deja como detalle).

## Decisions

### 1. La página y su ruta

`contractmaker/app.py` registra `/encargo/{number}`, con el número como texto, y crea
`JobPage(open_jobs, number)` (`ui/job_page.py`). `JobPage` lo convierte con
`ContractNumber.from_int` y pide el encargo a `OpenJobs.get`. Si el texto no es un número
de contrato (`ValueError`) o no existe (`KeyError`), muestra «No existe el encargo
20269999.» en un `EmptyState`, con `PageHeader` y su enlace de vuelta. Cada `except`
cubre solo su llamada, para no ocultar un error de programación.

Si existe, muestra `PageHeader("Encargo 20260031")`, `StatusBadge` y `JobDataForm`
(`ui/job_data_form.py`), con los campos «Cliente», «Proyecto» y «Fecha de comienzo». En
E1-H3.T1 los campos van en solo lectura (`readonly`): un campo editable que todavía no
guarda haría creer que el cambio se conserva. T2 abre los dos primeros y T3, la fecha.

- **Alternativa:** declarar el número como `int` en la ruta. `/encargo/abc` daría el error
  técnico de FastAPI, en inglés.

### 2. Abrir un encargo desde la lista

- **La fila:** `JobList` escucha `rowClick` y navega con `ui.navigate.to`. Del evento solo
  se pide el número de la fila.
- **El número:** la celda es una plantilla (`body-cell-contract_number`) con un enlace
  real, que se alcanza con el teclado y se abre en otra pestaña. Lleva `@click.stop`:
  sin él, abrirlo en otra pestaña con Ctrl abriría también el encargo en la actual.

La ruta se escribe en un solo sitio, `job_path(number)`, del que salen la plantilla y las
navegaciones. Va en `ui/base.py`, para que la lista y la página no dependan una de otra.

### 3. «← Encargos» navega desde el servidor

`PageHeader(title, *, back=False)` (en `ui/base.py`) es un título `text-h5` y, si se pide,
el enlace «← Encargos». El enlace conserva su `href`, pero un clic normal no lo sigue el
navegador: avisa al servidor, que navega. Ese aviso va por la misma conexión que el
guardado y detrás de él, así que la lista se pinta con el cambio ya hecho (CA-2). Con
Ctrl, Mayús o la tecla Comando se deja actuar al navegador. `HomePage` usa `PageHeader`
sin enlace, con lo que su título pasa de `text-h4` a `text-h5`, como pide la guía.

- **Alternativa:** un enlace normal. Es lo más simple, pero falló en la prueba.

### 4. Al crear un encargo se abre su página

`NewJobForm` avisa con `on_created(number)` y `HomePage` navega a la página. La
notificación desaparece (aprobado por el usuario el 19/12/2026). Al volver, la lista y el
formulario se construyen de nuevo (NiceGUI sirve las páginas con `no-store`), así que se
quitan el vaciado de los campos y el `refresh()` de `JobList`, que se quedan sin uso.

### 5. Guardar un campo

`JobDataForm` recuerda, para cada campo, el último texto que cargó o aplicó al encargo. Al
salir de un campo:

1. Si su texto es distinto del recordado, cambia **solo ese dato** en el encargo, pone en
   el campo el valor que ha quedado (sin espacios en los extremos), lo recuerda y guarda
   con `OpenJobs.save`.
2. Si es igual, no hace nada, salvo que haya un guardado pendiente de reintentar: entonces
   solo guarda.

Comparar con lo que mostraba el campo, y no con el encargo, es lo que protege a la otra
pestaña: si el cliente se corrigió allí, aquí el campo muestra el antiguo, y compararlo
con el encargo lo tomaría por un cambio y desharía la corrección. Como se cambia un encargo
con los métodos de `Job` y se guarda con `OpenJobs.save`, `OpenJobs` no necesita
operaciones nuevas; los tests con dos pestañas se hacen igual (C-APP-2).

- **Alternativa:** un método en `OpenJobs` por dato. Solo repetiría los de `Job`.
- **Alternativa:** guardar en cada pulsación. Una escritura en disco por tecla, y datos a
  medio escribir; RNF-7 confirma el cambio al salir del campo.

### 6. Si guardar falla

`JobDataForm` captura solo `JobNotSavedError` (ADR-0018), lo anota en el registro y muestra
un `Notice` `negative`: «No se ha podido guardar el cambio. Comprueba que se puede escribir
en el directorio de datos.». El aviso visible es lo que indica que hay un guardado
pendiente. Como se guarda el encargo entero, un guardado que va bien incluye todo lo
pendiente, y el aviso se quita.

El encargo en memoria se queda con lo escrito, y la lista y las demás pestañas lo muestran
aunque no esté guardado (decidido con el usuario el 19/12/2026, nota de riesgo de
E1-H3.T2).

- **Alternativa:** devolver el encargo a su valor anterior. Descartada en esa decisión.

### 7. La fecha de comienzo

`DateField` cambia su parámetro `on_blur` por `on_commit`, que salta al salir del campo
**y** al elegir un día en el calendario (`update:model-value` de `ui.date`, que se registra
después de su propio manejador y ve ya el texto nuevo). `NewJobForm` pasa a usarlo, y el
error de su fecha también desaparece al elegir un día.

En `JobDataForm`, la fecha pasa antes por `parse_date`. Si no es válida, se muestra el
error debajo y no se toca el encargo ni el texto recordado. Si lo es, se quita el error y
se sigue la decisión 5.

- **Alternativa:** usar `on_change` del calendario. Salta mientras se escribe, e
  intentaría guardar una fecha a medias.

### 8. Catálogo de estados

- `PageHeader`: con enlace de vuelta, sin enlace de vuelta.
- `JobPage`: con datos, sin datos, encargo que no existe.
- `JobDataForm`: con datos, vacío (T1); no guardado (T2); fecha no válida (T3).

Los componentes reciben el número en el constructor, así que el catálogo los pinta sin
necesitar páginas con parámetros.

### Comprobación de las decisiones (`/arch-decisions:map-decisions`)

Las decisiones 3, 5, 6 y 7 fijan una regla que seguirán las historias siguientes. El
usuario aprobó el 19/12/2026 llevarlas a la guía de interfaz (§5, «Editar»); cada una entra
con el ticket que la estrena. Ninguna otra contradice o amplía un ADR, cambia un formato de
datos ni añade una dependencia.

### Criterios, scenarios y tests

| Criterio | Scenario (spec) | Test | Ticket |
|---|---|---|---|
| CA-1 | «Un encargo se abre desde la lista y muestra sus datos» (`jobs`) | interfaz | E1-H3.T1 |
| CA-2 | «Un dato se completa o se corrige, y el cambio se ve en la lista» (`jobs`) | interfaz; el orden real, a mano en el navegador | E1-H3.T2 |
| CA-3 | «El proyecto y la fecha se pueden dejar vacíos» (`jobs`) | interfaz | E1-H3.T3 |
| CA-4 | «Un dato cambiado a solo espacios cuenta como vacío» (`jobs`) | interfaz | E1-H3.T2 |
| CA-5 | «La fecha de comienzo se completa cuando ya se conoce» (`jobs`) | interfaz | E1-H3.T3 |
| CA-6 | «Una fecha no válida no se acepta y se conserva la anterior» (`jobs`) | interfaz, leyendo la base de datos | E1-H3.T3 |
| CA-7 | «Se acepta cambiar a una fecha anterior a hoy» (`jobs`) | interfaz | E1-H3.T3 |
| CA-8 | «El número de contrato no se puede cambiar» (`jobs`) | interfaz | E1-H3.T1 |
| CA-9 | «Cierre forzado después de un cambio» (`job-storage`) | integración, con `SIGKILL`; que salir del campo guarda, en interfaz | E1-H3.T2 |
| CA-10 | «Si no se puede guardar un cambio, se avisa» (`jobs`) | interfaz | E1-H3.T2 |
| CA-11 | «Cambios en dos pestañas» y «Una pestaña con un dato antiguo no lo devuelve» (`job-storage`) | interfaz, dos usuarios | E1-H3.T2 |

## Risks / Trade-offs

- [Los tests con `user` no ejecutan el navegador: no ven el orden entre guardar y navegar,
  las plantillas de celda ni el calendario real] → Se prueban los manejadores y los textos
  de las plantillas, y la verificación de cada ticket recorre esos casos en Chrome.
- [Ir atrás con el teclado (Alt + ←) sin salir del campo pierde lo escrito en él] →
  Aceptado por RNF-7, que confirma el cambio al salir del campo. El botón Atrás se
  comprueba a mano en T2.
- [Tras un fallo al guardar, volver a abrir el encargo muestra lo escrito sin el aviso,
  aunque no esté guardado] → Es consecuencia de la decisión 6, aceptada por el usuario.
  Cualquier guardado posterior que vaya bien lo incluye; si se cierra la herramienta
  antes, se pierde.
- [La pestaña que muestra un dato antiguo lo sigue mostrando hasta volver a abrirla] →
  Aceptado en ADR-0016; la decisión 5 impide que lo guarde.
- [Cambian muchos tests de la lista, que creaban un encargo y miraban la misma página] →
  Se adaptan en la misma tarea que cambia la navegación, sin quitar lo que comprueban.
