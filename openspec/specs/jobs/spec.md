# jobs Specification

## Purpose

Crear encargos, conocer su estado y verlos en una lista. En I0 es una porción mínima;
E1 completa la creación y la lista (RF-1, RF-5, RF-6).

## Requirements

### Requirement: Crear un encargo con cliente, proyecto y fecha de comienzo
La página de inicio SHALL permitir crear un encargo con el cliente, el proyecto y la
fecha de comienzo, y cualquiera de los tres puede quedar vacío. Los espacios del
principio y del final de cada dato MUST quitarse, así que un dato formado solo por
espacios cuenta como vacío. El encargo nuevo MUST recibir su número de contrato y
quedar «en preparación», y al crearlo SHALL abrirse su página, donde el diseñador ve ese
número sin buscarlo (RF-1, RF-2).

#### Scenario: Crear un encargo
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo con el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho» y la fecha de comienzo 05/02/2027
- **THEN** existe el encargo con el cliente «Interiorismos García», el proyecto «Reforma para baño estrecho» y la fecha de comienzo 5 de febrero de 2027, en preparación

#### Scenario: El diseñador ve el número que le corresponde al crearlo
- **GIVEN** que no hay ningún encargo y es 2026
- **WHEN** el diseñador crea un encargo
- **THEN** se abre la página del encargo, con el título «Encargo 20260025»

#### Scenario: Se puede crear solo con el cliente
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo solo con el cliente «Interiorismos García»
- **THEN** existe el encargo 20260025 de «Interiorismos García», sin proyecto ni fecha de comienzo
- **AND** aparece en la lista de encargos al volver a ella

#### Scenario: Cliente vacío
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo sin cliente, sin proyecto y sin fecha de comienzo
- **THEN** existe el encargo 20260025 con el cliente, el proyecto y la fecha de comienzo vacíos

#### Scenario: Un dato de solo espacios cuenta como vacío
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo con un cliente, un proyecto y una fecha de comienzo formados solo por espacios
- **THEN** existe el encargo 20260025 con el cliente, el proyecto y la fecha de comienzo vacíos

#### Scenario: Se quitan los espacios de los extremos
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo con el cliente «  Interiorismos García » y el proyecto «Reforma  para baño estrecho »
- **THEN** existe el encargo con el cliente «Interiorismos García» y el proyecto «Reforma  para baño estrecho», con los espacios de dentro tal como se escribieron

#### Scenario: El formulario queda listo para el siguiente encargo
- **GIVEN** que el diseñador acaba de crear un encargo con los tres datos
- **WHEN** vuelve a la lista de encargos
- **THEN** los tres campos del formulario están vacíos

### Requirement: Lista de encargos
La página de inicio SHALL mostrar todos los encargos con su número de contrato, cliente,
proyecto, importe total («1.234,56 €»), la fecha del último PDF («dd/mm/aaaa», o «sin
generar» si no hay) y su estado, del número más alto al más bajo, sin paginar. Un dato
vacío MUST verse en blanco y un texto largo MUST verse entero. El importe total es el que
calcula el dominio con el IVA (RF-5, RF-17, RNF-6, RNF-10).

#### Scenario: Cada encargo muestra sus seis datos sin abrirlo
- **GIVEN** que existe el encargo 20260031 de «Interiorismos García», con el proyecto «Reforma para baño estrecho», sin entregables y sin PDF generado
- **WHEN** el diseñador abre la lista de encargos
- **THEN** la fila del encargo muestra: 20260031, «Interiorismos García», «Reforma para baño estrecho», «0,00 €», «sin generar» y «en preparación»

#### Scenario: Tres encargos
- **GIVEN** que existen los encargos 20260031, 20260032 y 20270033
- **WHEN** el diseñador abre la lista de encargos
- **THEN** aparecen en el orden 20270033, 20260032 y 20260031

#### Scenario: El estado se ve en castellano
- **GIVEN** que existen el encargo 20260031, en preparación, y el 20260032, con «PDF generado»
- **WHEN** el diseñador abre la lista de encargos
- **THEN** el estado del 20260031 es «en preparación» y el del 20260032, «PDF generado»

#### Scenario: Encargo recién creado
- **GIVEN** que el diseñador acaba de crear un encargo y está en su página
- **WHEN** vuelve a la lista con «← Encargos»
- **THEN** el encargo aparece en la lista

#### Scenario: La lista tiene los 500 encargos en 2 segundos o menos
- **GIVEN** que existen 500 encargos
- **WHEN** el diseñador abre la lista de encargos
- **THEN** en 2 segundos o menos están en la lista los 500 encargos, cada uno con sus seis datos, aunque haya que desplazarse para verlos todos

#### Scenario: Un dato vacío se ve en blanco
- **GIVEN** que existe el encargo 20260031, sin cliente y sin proyecto
- **WHEN** el diseñador abre la lista de encargos
- **THEN** en ese encargo, las casillas del cliente y del proyecto aparecen en blanco, sin ningún texto
- **AND** se ven igualmente su número, «0,00 €», «sin generar» y «en preparación»

#### Scenario: Un encargo creado en otra pestaña aparece al volver a cargar la lista
- **GIVEN** que la herramienta está abierta en dos pestañas y la lista solo tiene el encargo 20260031
- **WHEN** el diseñador crea en una pestaña el encargo 20260032 y, después, vuelve a cargar la lista en la otra pestaña
- **THEN** la lista de la segunda pestaña muestra el 20260032 y el 20260031

#### Scenario: Los nombres largos se ven enteros
- **GIVEN** que existe un encargo cuyo proyecto tiene 150 caracteres
- **WHEN** el diseñador abre la lista de encargos
- **THEN** el proyecto se ve entero, en varias líneas si hace falta, sin recortar

#### Scenario: La lista muestra el total calculado del encargo
- **GIVEN** que el encargo 20260031 tiene las horas del contrato 20240024 en tres entregables, que importan 159,40 €, 117,60 € y 93,40 €
- **WHEN** el diseñador vuelve a la lista de encargos
- **THEN** la fila del 20260031 muestra 448,18 €

### Requirement: Bloqueo con «PDF generado»
Generar el PDF SHALL pasar el encargo a «PDF generado». Un encargo con «PDF generado» MUST
rechazar cualquier cambio, y que se vuelva a generar su PDF, venga de donde venga la orden,
hasta que se vuelva a poner en preparación (RF-40).

#### Scenario: Cambio en un encargo con PDF generado
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se intenta cambiar su cliente
- **THEN** se rechaza con un error y el cliente no cambia

#### Scenario: Volver a poner en preparación
- **GIVEN** un encargo con «PDF generado»
- **WHEN** se vuelve a poner en preparación y se cambia su cliente
- **THEN** el cambio se acepta

### Requirement: Solo fechas de comienzo válidas
La fecha de comienzo MUST escribirse como «dd/mm/aaaa», con el día antes que el mes, y
SHALL aceptarse solo si existe en el calendario; una fecha anterior a hoy es válida. Si
no es válida, el diseñador MUST ver debajo del campo, en castellano, que la fecha no
existe y cómo se escribe, al salir del campo y al intentar crear el encargo, y el encargo MUST NOT crearse hasta que la corrija o la deje
vacía (RF-43).

#### Scenario: Una fecha que no existe no se acepta
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador intenta crear un encargo con la fecha de comienzo «31/02/2027»
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa»
- **AND** no se crea ningún encargo

#### Scenario: Un texto que no es una fecha no se acepta
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador intenta crear un encargo con la fecha de comienzo «mañana»
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa»
- **AND** no se crea ningún encargo

#### Scenario: El aviso sale al salir del campo
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador escribe «31/02/2027» en la fecha de comienzo y sale del campo
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa» debajo del campo, sin haber pulsado «Crear encargo»
- **AND** el campo conserva «31/02/2027»

#### Scenario: Corregida la fecha, el encargo se crea
- **GIVEN** que el diseñador ha intentado crear un encargo con la fecha «31/02/2027» y ha visto el aviso
- **WHEN** cambia la fecha a «28/02/2027» y crea el encargo
- **THEN** existe el encargo con la fecha de comienzo 28 de febrero de 2027 y el aviso desaparece

#### Scenario: Se acepta una fecha anterior a hoy
- **GIVEN** que hoy es 12/12/2026
- **WHEN** el diseñador crea un encargo con la fecha de comienzo 01/12/2026
- **THEN** existe el encargo con la fecha de comienzo 1 de diciembre de 2026, sin ningún aviso

#### Scenario: El día va antes que el mes
- **WHEN** se interpretan las fechas «05/02/2027» y «13/02/2027»
- **THEN** son el 5 y el 13 de febrero de 2027

#### Scenario: 29 de febrero de un año no bisiesto
- **WHEN** se interpreta la fecha «29/02/2027»
- **THEN** se rechaza porque no existe, y «29/02/2028» se acepta

### Requirement: Aviso si el encargo no se ha guardado
Si el encargo no se puede guardar, el diseñador MUST ver en pantalla, en castellano, un
aviso de que el encargo no se ha guardado y qué puede hacer, que se queda hasta el
siguiente intento. El formulario MUST conservar lo escrito, el encargo MUST NOT aparecer
en la lista y el detalle técnico SHALL ir solo al registro (RNF-7, RNF-10).

#### Scenario: Si no se puede guardar, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador crea un encargo de «Interiorismos García»
- **THEN** ve «No se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el encargo no aparece en la lista de encargos
- **AND** el campo del cliente sigue teniendo «Interiorismos García»

### Requirement: Lista vacía
Sin encargos, en el sitio de la lista el diseñador SHALL ver «Todavía no hay encargos.
Crea el primero con el formulario de arriba.», que remite al formulario de crear un
encargo de la misma página. Creado el primer encargo, al volver a la lista el aviso MUST
haber desaparecido y la lista SHALL mostrarlo (RF-6).

#### Scenario: Sin encargos, la lista lo indica y ofrece crear uno
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador abre la lista de encargos
- **THEN** ve «Todavía no hay encargos. Crea el primero con el formulario de arriba.»
- **AND** el formulario para crear un encargo está en la misma página, encima del aviso

#### Scenario: Al crear el primer encargo, la lista deja de estar vacía
- **GIVEN** que no hay ningún encargo y es 2026
- **WHEN** el diseñador crea desde la lista vacía un encargo de «Interiorismos García» y vuelve a la lista
- **THEN** ya no está el aviso de que no hay encargos
- **AND** la lista muestra el encargo 20260025 de «Interiorismos García»

### Requirement: Fecha del último PDF
Cada encargo SHALL tener la fecha de su último PDF generado, vacía mientras no se haya
generado ninguno (RF-5). Al generar el PDF, el encargo MUST quedarse con la fecha del
contrato y conservarla después de cerrar la herramienta, también de golpe (RF-4).

#### Scenario: Un encargo nuevo no tiene PDF
- **GIVEN** que no hay ningún encargo
- **WHEN** el diseñador crea un encargo
- **THEN** el encargo no tiene fecha del último PDF

#### Scenario: El encargo queda con «PDF generado» y la fecha del PDF
- **GIVEN** que el diseñador ha generado el contrato del encargo 20260031 el 01/02/2027
- **WHEN** la herramienta se cierra de golpe y la vuelve a abrir
- **THEN** la lista muestra el encargo con el estado «PDF generado» y la fecha del último PDF 01/02/2027

### Requirement: Abrir un encargo desde la lista
Cada encargo SHALL abrirse desde la lista, pulsando su fila o el enlace de su número, en
una página propia que muestra su número de contrato, su estado, su cliente, su proyecto y
su fecha de comienzo («dd/mm/aaaa»), con los datos vacíos en blanco, y un enlace para
volver a la lista. El número MUST NOT poder cambiarse. Un número que no existe MUST
decirlo en castellano (RF-7, RNF-2, RNF-10).

#### Scenario: Un encargo se abre desde la lista y muestra sus datos
- **GIVEN** que existe el encargo 20260031 de «Interiorismos García», sin proyecto y sin fecha de comienzo
- **WHEN** el diseñador pulsa su fila en la lista de encargos
- **THEN** ve «Encargo 20260031», el cliente «Interiorismos García», el proyecto y la fecha de comienzo vacíos, y el estado «en preparación»

#### Scenario: El número es un enlace al encargo
- **GIVEN** que existe el encargo 20260031
- **WHEN** el diseñador sigue el enlace de su número en la lista, con el teclado o en otra pestaña
- **THEN** se abre la página del encargo 20260031

#### Scenario: El número de contrato no se puede cambiar
- **GIVEN** que existe el encargo 20260031
- **WHEN** el diseñador abre su página
- **THEN** ve el número 20260031 como texto, y ningún campo de la página lo contiene

#### Scenario: Volver a la lista
- **GIVEN** que el diseñador tiene abierto el encargo 20260031
- **WHEN** pulsa «← Encargos»
- **THEN** ve la lista de encargos

#### Scenario: Un encargo que no existe
- **GIVEN** que no existe el encargo 20269999
- **WHEN** el diseñador abre la dirección `/encargo/20269999`
- **THEN** ve «No existe el encargo 20269999.» y el enlace para volver a la lista

#### Scenario: Una dirección que no lleva un número de contrato
- **WHEN** el diseñador abre la dirección `/encargo/abc`
- **THEN** ve «No existe el encargo abc.» y el enlace para volver a la lista

### Requirement: Cambiar el cliente y el proyecto de un encargo
La página del encargo SHALL permitir cambiar su cliente y su proyecto, y dejarlos vacíos.
Cada dato SHALL guardarse al salir de su campo, sin botón y sin decir nada si va bien, y
solo si el diseñador lo ha cambiado en ese campo. Los espacios de los extremos MUST
quitarse: un dato de solo espacios queda vacío (RF-7, RF-1, RNF-7).

#### Scenario: Un dato se completa o se corrige, y el cambio se ve en la lista
- **GIVEN** que el encargo 20260031 tiene el cliente «Interiorismos Garcia» y no tiene proyecto
- **WHEN** el diseñador lo abre, corrige el cliente a «Interiorismos García», escribe el proyecto «Reforma para baño estrecho» y vuelve a la lista
- **THEN** la lista muestra el 20260031 con el cliente «Interiorismos García» y el proyecto «Reforma para baño estrecho»

#### Scenario: El proyecto se puede dejar vacío
- **GIVEN** que el encargo 20260031 tiene el proyecto «Reforma para baño estrecho»
- **WHEN** el diseñador borra el proyecto y sale del campo
- **THEN** al volver a abrir el encargo, el proyecto está vacío

#### Scenario: Un dato cambiado a solo espacios cuenta como vacío
- **GIVEN** que el encargo 20260031 tiene el cliente «Interiorismos García»
- **WHEN** el diseñador cambia el cliente a un texto formado solo por espacios y sale del campo
- **THEN** el campo del cliente queda vacío
- **AND** al volver a abrir el encargo, el cliente está vacío

#### Scenario: Salir de un campo sin cambiarlo no guarda nada
- **GIVEN** que el diseñador tiene abierto el encargo 20260031
- **WHEN** entra en el campo del cliente y sale sin cambiarlo
- **THEN** el encargo no se guarda

### Requirement: Aviso si un cambio no se ha guardado
Si un cambio no se puede guardar, el diseñador MUST ver en la página del encargo, en
castellano, un aviso de que el cambio no se ha guardado y qué puede hacer. El campo MUST
conservar lo escrito y el detalle técnico SHALL ir solo al registro. El guardado SHALL
reintentarse al salir de cualquier campo, y el aviso MUST quedarse hasta que un guardado
vaya bien (RNF-7, RNF-10).

#### Scenario: Si no se puede guardar un cambio, se avisa
- **GIVEN** que el encargo 20260031 tiene el cliente «Interiorismos García» y el directorio de datos no admite escritura
- **WHEN** el diseñador cambia el cliente a «Estudio Martín» y sale del campo
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el campo del cliente sigue teniendo «Estudio Martín»

#### Scenario: El cambio se guarda al reintentarlo
- **GIVEN** que el cambio del cliente a «Estudio Martín» no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador entra en un campo y sale de él, aunque no lo cambie
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, el cliente es «Estudio Martín»

### Requirement: Cambiar la fecha de comienzo de un encargo
La página del encargo SHALL permitir escribir, corregir y borrar la fecha de comienzo, y
guardarla al salir del campo o al elegir un día en el calendario. Una fecha que no existe
MUST NOT guardarse: el diseñador ve debajo del campo, en castellano, que no existe, el
campo conserva lo escrito y el encargo, la fecha anterior. Una fecha anterior a hoy se
acepta sin aviso (RF-7, RF-43, RNF-10).

#### Scenario: La fecha de comienzo se completa cuando ya se conoce
- **GIVEN** que el encargo 20260031 no tiene fecha de comienzo
- **WHEN** el diseñador escribe la fecha de comienzo 05/02/2027 y sale del campo
- **THEN** al volver a abrir el encargo, su fecha de comienzo es 05/02/2027

#### Scenario: El proyecto y la fecha se pueden dejar vacíos
- **GIVEN** que el encargo 20260031 tiene el proyecto «Reforma para baño estrecho» y la fecha de comienzo 05/02/2027
- **WHEN** el diseñador borra el proyecto y la fecha de comienzo
- **THEN** al volver a abrir el encargo, el proyecto y la fecha de comienzo están vacíos

#### Scenario: Una fecha elegida en el calendario se guarda al elegirla
- **GIVEN** que el encargo 20260031 tiene la fecha de comienzo 05/02/2027
- **WHEN** el diseñador elige el 13 de febrero de 2027 en el calendario, sin hacer nada más
- **THEN** al volver a abrir el encargo, su fecha de comienzo es 13/02/2027

#### Scenario: Una fecha no válida no se acepta y se conserva la anterior
- **GIVEN** que el encargo 20260031 tiene la fecha de comienzo 05/02/2027
- **WHEN** el diseñador la cambia a «31/02/2027» y sale del campo
- **THEN** ve «La fecha no existe. Escríbela como dd/mm/aaaa» debajo del campo, que conserva «31/02/2027»
- **AND** al volver a abrir el encargo, su fecha de comienzo sigue siendo 05/02/2027

#### Scenario: El error de la fecha desaparece al corregirla
- **GIVEN** que el encargo 20260031 tiene la fecha de comienzo 05/02/2027 y el diseñador ve el error de «31/02/2027»
- **WHEN** vuelve a escribir 05/02/2027 y sale del campo
- **THEN** el error desaparece

#### Scenario: Se acepta cambiar a una fecha anterior a hoy
- **GIVEN** que hoy es 13/12/2026 y el encargo 20260031 no tiene fecha de comienzo
- **WHEN** el diseñador escribe la fecha de comienzo 01/12/2026 y sale del campo
- **THEN** la fecha se guarda, sin ningún aviso

### Requirement: Añadir entregables desde el catálogo
La página del encargo SHALL mostrar sus entregables en el orden en que se añadieron, o
decir que no tiene ninguno, y permitir añadir uno eligiendo su tipo entre los del
catálogo. El mismo tipo se puede añadir varias veces, y cada vez MUST crear un entregable
distinto, sin nota. Añadir uno SHALL guardarlo, sin más acciones (RF-9, RNF-7).

#### Scenario: Un entregable se añade eligiendo un tipo del catálogo
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador elige el tipo «Perspectiva peatonal interior» y pulsa «Añadir entregable»
- **THEN** el encargo muestra un entregable «Perspectiva peatonal interior», sin nota

#### Scenario: El mismo tipo se puede añadir varias veces
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior»
- **WHEN** el diseñador añade otro entregable del mismo tipo
- **THEN** el encargo muestra dos entregables «Perspectiva peatonal interior» distintos

#### Scenario: Los entregables aparecen en el orden en que se añaden
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador añade, por este orden, «Perspectiva peatonal exterior», «Perspectiva de planta con corte superior» y «Perspectiva peatonal interior»
- **THEN** el encargo los muestra en ese mismo orden, también al volver a abrirlo

#### Scenario: Un encargo sin entregables lo dice
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador lo abre
- **THEN** ve «Este encargo aún no tiene entregables. Añade el primero desde el catálogo.»

### Requirement: Elegir el tipo de entregable viendo su descripción
Al elegir un tipo de entregable, el diseñador SHALL ver su descripción completa, la que
irá al contrato, antes de añadirlo. Sin un tipo elegido MUST NOT poder añadirse nada.
Cambiar de tipo sin pulsar el botón MUST NOT cambiar el encargo (RF-9, RF-32, RNF-2).

#### Scenario: Se puede elegir entre los 8 tipos, cada uno con su descripción
- **GIVEN** que la herramienta se arranca por primera vez, sin configurar nada
- **WHEN** el diseñador elige, uno tras otro, cada tipo de entregable en el encargo 20260031
- **THEN** puede elegir los 8 tipos del catálogo y, con cada uno, ve su descripción completa

#### Scenario: Sin tipo elegido no se puede añadir
- **GIVEN** que existe el encargo 20260031
- **WHEN** el diseñador abre su página
- **THEN** no hay ningún tipo elegido y el botón «Añadir entregable» está deshabilitado

#### Scenario: Elegir un tipo no añade nada
- **GIVEN** que el encargo 20260031 no tiene entregables
- **WHEN** el diseñador elige un tipo, sin pulsar «Añadir entregable»
- **THEN** el encargo sigue sin entregables

### Requirement: Nota de un entregable
Cada entregable SHALL tener una nota opcional, que se escribe en la página del encargo y
se guarda al salir de su campo, solo si ha cambiado. Los espacios de los extremos MUST
quitarse: una nota de solo espacios queda vacía. La nota MUST NOT pasar de 140 caracteres
(RF-10, RNF-7).

#### Scenario: Cada entregable conserva su propia nota
- **GIVEN** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior»
- **WHEN** el diseñador escribe la nota «Vista de zona de baño» en el primero y «Vista de zona privada» en el segundo
- **THEN** al volver a abrir el encargo, cada entregable muestra su nota

#### Scenario: Una nota vacía o de solo espacios cuenta como ninguna
- **GIVEN** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior»
- **WHEN** el diseñador no escribe nota en el primero y escribe solo espacios en el segundo
- **THEN** al volver a abrir el encargo, los dos entregables aparecen sin nota

#### Scenario: La nota admite 140 caracteres, y ni uno más
- **GIVEN** que el encargo 20260031 tiene un entregable «Perspectiva peatonal interior»
- **WHEN** el diseñador escribe una nota de 140 caracteres e intenta escribir uno más
- **THEN** la nota se queda con los 140 caracteres, enteros, y el carácter 141 no se escribe

#### Scenario: Salir de una nota sin cambiarla no guarda nada
- **GIVEN** que el encargo 20260031 tiene un entregable con la nota «Vista de zona de baño»
- **WHEN** el diseñador entra en el campo de la nota y sale sin cambiarla
- **THEN** el encargo no se guarda

### Requirement: Quitar un entregable
La página del encargo SHALL permitir quitar cada entregable con una sola acción, que se
guarda sin más. Los demás entregables MUST conservar su orden y su nota, incluida la que
se acaba de escribir. Si el entregable tiene horas, quitarlo MUST pedir confirmación antes,
y si se cancela, el entregable sigue con sus horas; uno sin horas se quita sin preguntar
(RF-11, RNF-7).

#### Scenario: Al quitar un entregable, solo se va ese
- **GIVEN** que el encargo 20260031 tiene dos entregables «Perspectiva peatonal interior», uno con la nota «Vista de zona de baño» y otro con «Vista de zona privada»
- **WHEN** el diseñador quita el de «Vista de zona de baño»
- **THEN** el encargo muestra solo el entregable «Perspectiva peatonal interior» con la nota «Vista de zona privada», también al volver a abrirlo

#### Scenario: Al quitar el último, el encargo dice que no tiene entregables
- **GIVEN** que el encargo 20260031 tiene un solo entregable
- **WHEN** el diseñador lo quita
- **THEN** ve «Este encargo aún no tiene entregables. Añade el primero desde el catálogo.»

#### Scenario: Quitar uno nada más escribir la nota de otro
- **GIVEN** que el encargo 20260031 tiene dos entregables y el diseñador acaba de escribir «Vista de zona privada» en la nota del segundo, sin salir del campo
- **WHEN** pulsa «Quitar» en el primero
- **THEN** al volver a abrir el encargo, solo está el segundo, con la nota «Vista de zona privada»

#### Scenario: Quitar un entregable con horas pide confirmación, que se puede cancelar
- **GIVEN** que el encargo 20260031 tiene un entregable con 8 horas en la 140-110
- **WHEN** el diseñador lo quita y cancela la confirmación
- **THEN** el entregable sigue en el encargo con sus 8 horas, también al volver a abrirlo

#### Scenario: Al confirmar, el entregable con horas se quita
- **GIVEN** que el encargo 20260031 tiene un entregable con 8 horas en la 140-110
- **WHEN** el diseñador lo quita y confirma
- **THEN** el entregable desaparece del encargo, también al volver a abrirlo

#### Scenario: Un entregable sin horas se quita sin preguntar
- **GIVEN** que el encargo 20260031 tiene un entregable con sus órdenes habituales, sin horas
- **WHEN** el diseñador lo quita
- **THEN** el entregable desaparece sin que se pida confirmación

### Requirement: Un solo aviso de cambio no guardado en la página del encargo
El aviso de que un cambio no se ha guardado SHALL ser uno para toda la página del encargo,
sea de sus datos, sus entregables, sus notas, sus horas, su documentación, su urgencia o sus plazos acordados, y
MUST seguir a la vista al desplazarse por ella. Lo cambiado MUST seguir en pantalla. Cualquier
guardado posterior que vaya bien SHALL incluir lo pendiente y quitar el aviso, venga del dato
que venga (RNF-7, RNF-10).

#### Scenario: Si no se puede guardar un entregable, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador añade un entregable al encargo 20260031
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el entregable añadido se sigue viendo

#### Scenario: Un cambio en los datos guarda el entregable pendiente
- **GIVEN** que un entregable añadido no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador sale del campo del cliente, aunque no lo cambie
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, el entregable está

#### Scenario: Si no se puede guardar un documento, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador marca un tipo de documentación en el encargo 20260031
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** la casilla sigue marcada

#### Scenario: Un documento guarda lo pendiente
- **GIVEN** que un cambio del cliente no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador marca un tipo de documentación
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, tiene el cliente cambiado y pide ese documento

#### Scenario: Si no se pueden guardar las horas, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador escribe horas en una orden del encargo 20260031 y sale del campo
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** la orden sigue mostrando esas horas y su importe

#### Scenario: Unas horas guardan lo pendiente
- **GIVEN** que unas horas no se han podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador sale del campo de las horas de cualquier orden, aunque no lo cambie
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, la orden tiene esas horas

#### Scenario: Si no se puede guardar la urgencia, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador marca como urgente el encargo 20260031
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** la casilla sigue marcada y los importes llevan el recargo

#### Scenario: La urgencia guarda lo pendiente
- **GIVEN** que un cambio del cliente no se ha podido guardar y el directorio de datos vuelve a admitir escritura
- **WHEN** el diseñador marca el encargo como urgente
- **THEN** el aviso desaparece
- **AND** al volver a abrir el encargo, tiene el cliente cambiado y es urgente

#### Scenario: Si no se puede guardar el plazo acordado, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador pone un plazo acordado de 3 días en el encargo 20260031, urgente
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el campo sigue mostrando el 3

#### Scenario: Si no se puede guardar el plazo de cambios acordado, se avisa
- **GIVEN** que el directorio de datos no admite escritura
- **WHEN** el diseñador pone un plazo de cambios de 7 días en el encargo 20260031, no urgente
- **THEN** ve «No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el campo sigue mostrando el 7

### Requirement: Elegir la documentación requerida
La página del encargo SHALL mostrar los tipos de documentación del catálogo, cada uno con
una casilla, marcada si el encargo pide ese documento. Marcarla SHALL añadirlo y
desmarcarla SHALL quitarlo, y cada cambio se guarda sin más acciones. Un encargo MUST NOT
pedir dos veces la misma descripción. Si no pide ninguna, MUST decirlo (RF-12, RNF-7).

#### Scenario: Un tipo de documentación se añade desde el catálogo
- **GIVEN** que el encargo 20260031 no pide ninguna documentación
- **WHEN** el diseñador marca «Plano arquitectónico ortogonal de planta…»
- **THEN** el encargo pide ese documento, también al volver a abrirlo

#### Scenario: Un tipo ya añadido no se puede añadir otra vez
- **GIVEN** que el encargo 20260031 ya pide «Plano arquitectónico ortogonal de planta…»
- **WHEN** el diseñador abre su página
- **THEN** ese tipo aparece una sola vez, con la casilla marcada, y no hay otra forma de añadirlo

#### Scenario: Un tipo quitado deja de aparecer en el encargo
- **GIVEN** que el encargo 20260031 pide «Plano arquitectónico ortogonal de planta…» y «Plano arquitectónico ortogonal de alzado…»
- **WHEN** el diseñador desmarca el de planta
- **THEN** el encargo solo pide «Plano arquitectónico ortogonal de alzado…», también al volver a abrirlo

#### Scenario: Un tipo quitado se puede volver a añadir
- **GIVEN** que el diseñador ha quitado «Plano arquitectónico ortogonal de planta…» del encargo 20260031
- **WHEN** lo vuelve a marcar
- **THEN** el encargo lo pide de nuevo, una sola vez

#### Scenario: Un encargo sin documentación lo dice
- **GIVEN** que el encargo 20260031 no pide ninguna documentación
- **WHEN** el diseñador lo abre
- **THEN** ve «Este encargo aún no pide documentación. Marca la que debe aportar el cliente.» y ninguna casilla marcada

### Requirement: Orden de la documentación requerida
La documentación de un encargo SHALL aparecer en el orden que cada tipo tenía en el
catálogo al añadirse, sea cual sea el orden en que se añadió. Reordenar después el catálogo
MUST NOT cambiar el orden de lo ya añadido. Si dos documentos tenían la misma posición, va
antes el que se añadió antes (RF-12, RF-39).

#### Scenario: La documentación aparece en el orden del catálogo
- **GIVEN** que el encargo 20260031 no pide ninguna documentación
- **WHEN** el diseñador añade, por este orden, «Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas», «Plano arquitectónico ortogonal de alzado…» y «Plano arquitectónico ortogonal de planta…»
- **THEN** el encargo los pide en el orden del catálogo: el plano de planta, el plano de alzado y los esquemas de puertas y ventanas

#### Scenario: Reordenar el catálogo no cambia un encargo
- **GIVEN** que el encargo 20260031 pide el plano de planta y el plano de alzado, añadidos cuando eran el primero y el segundo del catálogo
- **WHEN** el catálogo se cambia para que el alzado vaya antes que la planta y la herramienta se reinicia
- **THEN** el encargo los sigue pidiendo en el orden planta y alzado

#### Scenario: Dos documentos que tenían la misma posición
- **GIVEN** que el encargo 20260031 pide el plano de planta, añadido cuando era el primero del catálogo, y que ahora el primero es el plano de alzado
- **WHEN** el diseñador añade el plano de alzado
- **THEN** el encargo los pide en el orden planta y alzado

### Requirement: Descripción entera de la documentación
Cada tipo de documentación SHALL verse en la página del encargo con su descripción
completa, la que irá al contrato, sin recortar, esté o no marcado. La herramienta SHALL
ofrecer los 6 tipos de la plantilla desde el primer arranque (RF-12, RF-32, RNF-2).

#### Scenario: El catálogo tiene los 6 tipos de documentación desde el primer arranque
- **GIVEN** que la herramienta se arranca por primera vez, sin configurar nada
- **WHEN** el diseñador abre el encargo 20260031
- **THEN** puede elegir entre los 6 tipos de la plantilla, en su mismo orden y cada uno con su descripción completa

#### Scenario: Las descripciones se ven enteras
- **GIVEN** que el encargo 20260031 pide «Plano arquitectónico ortogonal de planta…», cuya descripción tiene 248 caracteres
- **WHEN** el diseñador abre su página
- **THEN** la descripción se ve entera, en varias líneas si hace falta, sin recortar

### Requirement: Documentación que ya no está en el catálogo
Un documento del encargo cuya descripción ya no está en el catálogo SHALL seguir
apareciendo en su página, marcado y con la descripción que tenía al añadirse. Un texto
corregido en el catálogo cuenta como otro tipo. Al quitar ese documento, MUST desaparecer
de la página, porque solo se puede añadir lo que tiene el catálogo (RF-12, RF-39).

#### Scenario: Una descripción corregida en el catálogo no cambia el encargo
- **GIVEN** que el encargo 20260031 pide el plano de planta y que después se ha corregido su descripción en el catálogo
- **WHEN** el diseñador abre el encargo
- **THEN** ve marcado el documento con la descripción anterior y, sin marcar, el tipo con la descripción corregida

#### Scenario: Quitar un documento que ya no está en el catálogo
- **GIVEN** que el encargo 20260031 pide un documento que se ha borrado del catálogo
- **WHEN** el diseñador lo desmarca
- **THEN** el encargo deja de pedirlo y desaparece de la página

### Requirement: Página de un encargo con «PDF generado»
La página de un encargo con «PDF generado» SHALL mostrar todos sus datos y el aviso «PDF
generado el dd/mm/aaaa. Para cambiar algo, vuelve a ponerlo en preparación.», con el botón «Poner en
preparación». Sus campos MUST estar en solo lectura, no deshabilitados, y MUST NOT haber ningún
botón ni desplegable para añadir, quitar o generar (RF-7, RF-40).

#### Scenario: Un encargo con «PDF generado» se puede leer, pero no cambiar
- **GIVEN** que el encargo 20260031 tiene el PDF generado el 01/02/2027
- **WHEN** el diseñador lo abre
- **THEN** ve todos sus datos, sus entregables con sus notas, órdenes, horas e importes, su documentación, sus totales y sus plazos, y «PDF generado el 01/02/2027. Para cambiar algo, vuelve a ponerlo en preparación.» con el botón «Poner en preparación»
- **AND** no puede cambiar el cliente, el proyecto, la fecha de comienzo, los entregables, sus notas, la documentación, las órdenes ni las horas, ni volver a generar el contrato

#### Scenario: La página pasa a solo lectura al generar
- **GIVEN** que el diseñador tiene abierto un encargo completo
- **WHEN** genera el contrato
- **THEN** la misma página pasa a mostrar «PDF generado», el aviso con la fecha y su botón, y sus datos en solo lectura, sin volver a cargarla

### Requirement: Otra ventana no cambia un encargo con «PDF generado»
Una ventana que se abrió antes de generar el PDF MUST NOT cambiar el encargo ni volver a
generar el contrato. Al intentarlo, SHALL pasar a mostrar el encargo tal como está, en solo
lectura y con el aviso de su «PDF generado» a la vista (RF-40, RNF-7).

#### Scenario: Otra ventana abierta tampoco puede cambiarlo
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas y en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador cambia unas horas
- **THEN** el encargo y su PDF no cambian, y la segunda ventana avisa de que el encargo tiene el PDF generado y muestra las horas con las que salió

#### Scenario: Otra ventana abierta no puede volver a generar el contrato
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas y en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador intenta generar el contrato
- **THEN** el PDF no cambia, y la segunda ventana avisa de que el encargo tiene el PDF generado

#### Scenario: Ningún cambio desde otra ventana llega al encargo
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas y en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador intenta cambiar el cliente, el proyecto, la fecha de comienzo, una nota o la documentación, o añadir o quitar un entregable o una orden
- **THEN** en cada caso el encargo no cambia y la segunda ventana avisa de que tiene el PDF generado

### Requirement: Volver a poner en preparación desde la página
El botón «Poner en preparación» SHALL devolver el encargo a «en preparación» con una sola acción, sin
pedir confirmación, y guardarlo. La misma página MUST pasar a dejar cambiar todo lo que estaba
bloqueado, sin volver a cargarla. El encargo MUST conservar la fecha de su último PDF, y el fichero
MUST NOT cambiar (RF-7, RF-40, RF-5).

#### Scenario: Un encargo con «PDF generado» vuelve a «en preparación» con una sola acción
- **GIVEN** el encargo 20260031 de «Interiorismos García», con «PDF generado» el 01/02/2027
- **WHEN** el diseñador lo abre desde la lista y pulsa «Poner en preparación»
- **THEN** el encargo pasa a «en preparación» sin pedir confirmación
- **AND** la lista lo muestra «en preparación», con 01/02/2027 como fecha del último PDF

#### Scenario: De vuelta en preparación se puede cambiar todo
- **GIVEN** que el diseñador ha puesto en preparación el encargo 20260031
- **WHEN** cambia el cliente, el proyecto, la fecha de comienzo, una nota y unas horas, y añade y quita un entregable, una orden y un tipo de documentación
- **THEN** al volver a abrir el encargo están todos los cambios
- **AND** la lista muestra el cliente, el proyecto y el total nuevos

#### Scenario: El PDF anterior sigue ahí mientras se corrige
- **GIVEN** el encargo 20260031, con «PDF generado» y «20260031 - Interiorismos García.pdf» en el directorio de salida
- **WHEN** el diseñador lo pone en preparación y cambia el cliente y unas horas, sin generar el contrato
- **THEN** «20260031 - Interiorismos García.pdf» sigue en el directorio de salida, sin cambios

#### Scenario: La vuelta a preparación se conserva tras un cierre forzado
- **GIVEN** que el diseñador acaba de poner en preparación el encargo 20260031
- **WHEN** la herramienta se cierra de golpe y la vuelve a abrir
- **THEN** el encargo sigue «en preparación» y se puede editar

### Requirement: Aviso si no se puede poner en preparación
Si la vuelta a «en preparación» no se puede guardar, el diseñador MUST ver un aviso de que no se ha
podido y de qué directorio debe comprobar. El encargo MUST seguir con «PDF generado» y sin poder
editarse, en todas las ventanas y en lo guardado, y SHALL poder volver a intentarse (RF-40, RNF-7,
RNF-10).

#### Scenario: Si no se puede guardar la vuelta a preparación, se avisa
- **GIVEN** el encargo 20260031, con «PDF generado», y que no se puede escribir en el directorio de datos
- **WHEN** el diseñador pulsa «Poner en preparación»
- **THEN** ve «El encargo no se ha puesto en preparación, porque no se ha podido guardar. Comprueba que se puede escribir en el directorio de datos.»
- **AND** el encargo sigue con «PDF generado» y no se puede editar

#### Scenario: Se puede volver a intentar
- **GIVEN** que poner el encargo en preparación acaba de fallar, y que ya se puede escribir en el directorio de datos
- **WHEN** el diseñador pulsa otra vez «Poner en preparación»
- **THEN** el encargo pasa a «en preparación», el aviso desaparece y se puede editar

### Requirement: Una ventana atrasada no deshace lo corregido en otra
Al pulsar «Poner en preparación» en una ventana que se pintó antes de que otra lo hiciera, la
herramienta MUST NOT mostrar ningún error ni deshacer ningún cambio. La ventana SHALL pasar a mostrar
el encargo tal como está, y dejar editarlo (RF-40, RNF-7).

#### Scenario: Poner en preparación desde una ventana atrasada
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas con «PDF generado», y que en la primera el diseñador lo ha puesto en preparación y ha cambiado el proyecto a «Reforma de baño y aseo»
- **WHEN** en la segunda pulsa «Poner en preparación»
- **THEN** no aparece ningún error, y la segunda ventana muestra el encargo «en preparación», con el proyecto «Reforma de baño y aseo», y deja editarlo

### Requirement: Calendario sin fechas en otro formato
El calendario de la fecha de comienzo MUST NOT mostrar ninguna fecha fuera del formato español. No tiene
cabecera con la fecha elegida, que se ve en el campo como «dd/mm/aaaa». Los nombres de los meses y de los
días MUST salir en castellano, con la semana empezando en lunes (RF-43, RNF-10).

#### Scenario: El calendario no pone el mes antes del día
- **GIVEN** un encargo con la fecha de comienzo 25 de diciembre de 2026 y el navegador en inglés
- **WHEN** el diseñador abre el calendario de la fecha de comienzo
- **THEN** no ve «Vie, Dic 25» ni ninguna otra fecha con el mes antes del día
- **AND** el campo muestra «25/12/2026»

### Requirement: Marcar un encargo como urgente
La página del encargo SHALL mostrar una casilla «Urgente», marcada si el encargo lo es.
Marcarla o desmarcarla SHALL cambiarlo, y el cambio se guarda sin más acciones. Un encargo
MUST NOT ser urgente hasta que el diseñador lo marca, tampoco los creados antes de que la
herramienta permitiera marcarlo (RF-13, RNF-7).

#### Scenario: Un encargo recién creado no es urgente
- **WHEN** el diseñador crea un encargo
- **THEN** su página muestra la casilla «Urgente» sin marcar y ningún recargo por urgencia

#### Scenario: Un encargo anterior a la urgencia no es urgente
- **GIVEN** un encargo con un total de 448,18 €, creado antes de que la herramienta permitiera marcar la urgencia
- **WHEN** el diseñador lo abre
- **THEN** la casilla «Urgente» está sin marcar, no aparece ningún recargo y el total sigue siendo 448,18 €

#### Scenario: La marca se conserva aunque la herramienta se cierre de golpe
- **GIVEN** que el diseñador acaba de marcar como urgente el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €)
- **WHEN** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir
- **THEN** el encargo sigue marcado como urgente, con un total de 672,28 €

#### Scenario: Desmarcar también se conserva
- **GIVEN** que el encargo 20260031 está guardado como urgente
- **WHEN** el diseñador lo desmarca y lo vuelve a abrir
- **THEN** la casilla «Urgente» está sin marcar

### Requirement: La lista muestra el total con el recargo
El importe total de un encargo urgente en la lista de encargos SHALL ser el mismo que en su
página, con el recargo por urgencia (RF-5, RF-37).

#### Scenario: La lista muestra el total de un encargo urgente
- **GIVEN** que el diseñador ha marcado como urgente el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €)
- **WHEN** vuelve a la lista de encargos
- **THEN** la fila del 20260031 muestra 672,28 €

### Requirement: Una ventana atrasada no quita la urgencia
Una ventana que se pintó antes de que otra cambiara la urgencia MUST NOT deshacer ese cambio
al guardar otro dato, y SHALL ponerse al día con él: la casilla, el recargo, los importes y
los plazos (RF-13, RNF-7, ADR-0016).

#### Scenario: Un cambio de horas en una ventana atrasada conserva la marca
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024, está abierto en dos ventanas, y que en la primera el diseñador lo ha marcado como urgente
- **WHEN** en la segunda cambia la 140-110 del segundo entregable de 8 a 7 horas
- **THEN** la segunda ventana muestra la casilla «Urgente» marcada y un total de 659,57 €
- **AND** al volver a abrir el encargo se ven los dos cambios

#### Scenario: Marcar lo que ya se marcó en otra ventana
- **GIVEN** que el encargo 20260031 está abierto en dos ventanas, y que en la primera el diseñador lo ha marcado como urgente
- **WHEN** en la segunda, que todavía lo muestra sin marcar, lo marca
- **THEN** la casilla queda marcada, sin ningún error, y el encargo es urgente

### Requirement: La urgencia de un encargo con «PDF generado»
Con «PDF generado», la página SHALL mostrar si el encargo es urgente y su recargo, y MUST NOT
dejar cambiar la marca, tampoco desde una ventana que se abrió antes de generar. De vuelta en
preparación, el encargo MUST conservar la marca, y SHALL poder cambiarse (RF-13, RF-40).

#### Scenario: Con «PDF generado», la marca se ve, pero no se cambia
- **GIVEN** el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €), marcado como urgente y con «PDF generado»
- **WHEN** el diseñador lo abre
- **THEN** ve la casilla «Urgente» marcada y el recargo de 185,20 €
- **AND** no puede desmarcarla, ni con el ratón ni con el teclado

#### Scenario: Otra ventana abierta tampoco puede cambiar la marca
- **GIVEN** que el encargo 20260031, con las horas del contrato 20240024 (subtotal de 370,40 €), que no es urgente, está abierto en dos ventanas, y que en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador lo marca como urgente
- **THEN** el encargo sigue sin ser urgente, con un total de 448,18 €
- **AND** la segunda ventana avisa de que tiene el PDF generado y muestra la casilla sin marcar

#### Scenario: De vuelta en preparación, la marca se conserva y se puede cambiar
- **GIVEN** que el encargo 20260031 está marcado como urgente y con «PDF generado»
- **WHEN** el diseñador lo pone en preparación
- **THEN** la casilla «Urgente» sigue marcada, y al desmarcarla el encargo deja de ser urgente

### Requirement: El plazo acordado se conserva con el encargo
El plazo acordado SHALL guardarse al salir de su campo, sin más acciones (RF-38, RNF-7).

#### Scenario: El plazo acordado se conserva aunque la herramienta se cierre de golpe
- **GIVEN** que el diseñador ha puesto un plazo de 3 días en el encargo 20260031, urgente, y ha pasado a otro dato
- **WHEN** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir
- **THEN** el encargo tiene un plazo de realización de 3 días laborables

### Requirement: Una ventana atrasada no deshace el plazo acordado
Un cambio hecho en una ventana que aún no muestra el plazo acordado en otra MUST NOT deshacerlo (RF-38, RNF-7).

#### Scenario: Un cambio de proyecto en una ventana atrasada conserva el plazo
- **GIVEN** que el encargo 20260031, urgente, está abierto en dos ventanas y en la primera el diseñador ha puesto un plazo de 3 días
- **WHEN** en la segunda cambia el proyecto a «Reforma de baño y aseo»
- **THEN** al volver a abrir el encargo se ven los dos cambios

### Requirement: El plazo acordado de un encargo con «PDF generado»
Con «PDF generado», el campo del plazo acordado SHALL verse en solo lectura, y ninguna ventana MUST poder cambiarlo (RF-38, RF-40).

#### Scenario: Con «PDF generado», el plazo se ve, pero no se cambia
- **GIVEN** que el encargo 20260031, urgente, tiene un plazo acordado de 3 días y «PDF generado»
- **WHEN** el diseñador lo abre
- **THEN** ve 3 días laborables de realización y no puede cambiarlos
- **AND** si lo pone en preparación, siguen siendo 3 y ya puede cambiarlos

#### Scenario: Otra ventana abierta tampoco puede cambiar el plazo
- **GIVEN** que el encargo 20260031, urgente, está abierto en dos ventanas y en la primera se ha generado el contrato con 5 días laborables
- **WHEN** en la segunda el diseñador pone un plazo de 3 días
- **THEN** el encargo sigue con 5 días laborables
- **AND** la segunda ventana avisa de que tiene el PDF generado

### Requirement: La tarifa de un encargo con «PDF generado»
En un encargo con «PDF generado», la tarifa de cada orden SHALL verse en su campo en solo lectura, y
MUST NOT poder cambiarse desde ninguna ventana hasta que el encargo vuelva a ponerse en preparación
(RF-16, RF-40).

#### Scenario: Con «PDF generado» no se cambia la tarifa
- **GIVEN** un encargo con «PDF generado»
- **WHEN** el diseñador intenta cambiar una tarifa
- **THEN** no puede

#### Scenario: De vuelta en preparación, la tarifa se puede cambiar
- **GIVEN** un encargo con «PDF generado»
- **WHEN** el diseñador lo pone en preparación y cambia una tarifa
- **THEN** la tarifa cambia

#### Scenario: Otra ventana abierta no cambia la tarifa
- **GIVEN** un encargo abierto en dos ventanas, y que en la primera se ha generado el contrato
- **WHEN** en la segunda el diseñador cambia una tarifa
- **THEN** el encargo no cambia, y la segunda ventana avisa de que tiene el PDF generado

### Requirement: Una ventana atrasada no deshace la tarifa pactada
Una ventana abierta antes de cambiar una tarifa en otra MUST NOT devolver la tarifa anterior al guardar
otros datos ni al salir de un campo de tarifa sin cambiarlo (RF-16, RNF-7).

#### Scenario: Cambiar las horas en una ventana atrasada conserva la tarifa
- **GIVEN** un encargo abierto en dos ventanas, y que en la primera se ha cambiado a 30 la tarifa de la 140-100
- **WHEN** en la segunda el diseñador entra y sale del campo de esa tarifa sin tocarlo y cambia unas horas
- **THEN** el encargo conserva la 140-100 a 30,00 €/h, y la segunda ventana pasa a mostrarla

### Requirement: El plazo de cambios acordado se conserva con el encargo
El plazo de cambios acordado SHALL guardarse al salir de su campo, sin más acciones (RF-20, RNF-7).

#### Scenario: El plazo de cambios acordado se conserva aunque la herramienta se cierre de golpe
- **GIVEN** que el diseñador ha puesto un plazo de cambios de 7 días en el encargo 20260031, no urgente, y ha pasado a otro dato
- **WHEN** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir
- **THEN** el encargo tiene un plazo de cambios de 7 días laborables

### Requirement: Una ventana atrasada no deshace el plazo de cambios acordado
Un cambio hecho en una ventana que aún no muestra el plazo de cambios acordado en otra MUST NOT deshacerlo (RF-20, RNF-7).

#### Scenario: Un cambio de proyecto en una ventana atrasada conserva el plazo de cambios
- **GIVEN** que el encargo 20260031, no urgente, está abierto en dos ventanas y en la primera el diseñador ha puesto un plazo de cambios de 7 días
- **WHEN** en la segunda cambia el proyecto a «Reforma de baño y aseo»
- **THEN** al volver a abrir el encargo se ven los dos cambios

### Requirement: El plazo de cambios acordado de un encargo con «PDF generado»
Con «PDF generado», el campo del plazo de cambios acordado SHALL verse en solo lectura, y ninguna ventana MUST poder cambiarlo (RF-20, RF-40).

#### Scenario: Con «PDF generado», el plazo de cambios se ve, pero no se cambia
- **GIVEN** que el encargo 20260031, no urgente, tiene un plazo de cambios acordado de 7 días y «PDF generado»
- **WHEN** el diseñador lo abre
- **THEN** ve 7 días laborables de cambios y no puede cambiarlos
- **AND** si lo pone en preparación, siguen siendo 7 y ya puede cambiarlos

#### Scenario: Otra ventana abierta tampoco puede cambiar el plazo de cambios
- **GIVEN** que el encargo 20260031, no urgente, está abierto en dos ventanas y en la primera se ha generado el contrato con 10 días laborables de cambios
- **WHEN** en la segunda el diseñador pone un plazo de cambios de 7 días
- **THEN** el encargo sigue con 10 días laborables de cambios
- **AND** la segunda ventana avisa de que tiene el PDF generado
