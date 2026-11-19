# ContractMaker — Borrador de alcance

> **Borrador del 19/11/2026.** Es el punto de partida para el PRD. Cuando exista el PRD,
> este documento ya no se actualiza y, si los dos no coinciden, manda el PRD.

## Problema

Preparar el contrato y el presupuesto de un encargo de 3DMagister exige muchos pasos
manuales con LibreOffice: copiar párrafos y filas, borrar cláusulas que no tocan,
enlazar hojas, incrustar objetos y recordar el procedimiento o tener que consultarlo.
Ese trabajo se suma al de estimar, que ya cuesta por sí solo, y hace fácil
equivocarse.

## Usuarios

**Usuario primario:** el diseñador de 3DMagister, cuando prepara la oferta de un
encargo nuevo antes de enviarla al cliente. Usa una herramienta personal y privada.

**No-usuarios:**

- Clientes: solo reciben el PDF del contrato y nunca tocan la herramienta.
- Cualquier persona externa: no hay acceso público.
- Evaluadores del máster: si prueban la herramienta, lo hacen en el papel del
  diseñador, así que no son un perfil aparte.

## Cómo se resuelve hoy

El proceso usa una hoja de registro de contratos, una plantilla de presupuesto con
hoja privada y pública, una plantilla de contrato con combinación de correspondencia
y dos documentos de catálogo (tipos de entregable y especificaciones). Un documento
de instrucciones describe los pasos, y hay que seguirlo cada vez.

Lo que cuesta:

- Tiempo, que se suma al de estimar.
- Copiar a mano un bloque de filas por cada perspectiva en el presupuesto y un
  párrafo por cada entregable y cada especificación en el contrato.
- Borrar cláusulas a mano según el caso.
- Errores: un contrato no urgente salió con la cláusula de urgencias.

## Propuesta de valor (primera versión)

Para el diseñador de 3DMagister que prepara la oferta de un encargo, ContractMaker
permite pasar de la estimación a un contrato en PDF listo para enviar en un único
flujo guiado. No hace falta copiar trozos de documentos, borrar cláusulas a mano ni
consultar instrucciones, como sí ocurre hoy con las plantillas de LibreOffice.

## Alcance del MVP

### Dentro

| Candidato | Por qué entra |
|---|---|
| Crear un encargo con el nombre del cliente, el nombre del proyecto y la fecha de comienzo | El contrato muestra estos datos. |
| Elegir los entregables de una lista, con una nota libre en cada uno | Elimina copiar párrafos. La nota distingue imágenes del mismo tipo. |
| Elegir de una lista la documentación que tiene que aportar el cliente | Elimina copiar párrafos en la sección de especificaciones. |
| Marcar el encargo como urgente | Pone la cláusula de urgencias y quita el plazo de cambios en un solo gesto. |
| Cada entregable crea su entrada en el presupuesto | Evita copiar filas entre documentos. |
| Estimar cada entregable con horas por orden de trabajo, a la tarifa de cada orden | Es como se estima hoy, y ahí estaba el copiar bloques de filas. |
| Cambiar la tarifa de una orden de trabajo para un encargo concreto | Hoy se hace en la hoja. La tarifa de la lista sirve como valor por defecto. |
| Calcular el importe, el IVA, el anticipo, el último pago, el plazo de realización y el plazo de cambios (el doble del de realización, salvo urgencia) | Hoy salen de fórmulas de la hoja y se trasladan a mano. |
| Ver el desglose de la estimación en la pantalla | Sustituye a la hoja «presupuesto privado». |
| Revisar y editar un encargo antes de exportarlo, con una lista de encargos para volver a ellos | Sirve para corregir y completar la oferta antes de enviarla. |
| Editar un encargo ya exportado y volver a generar el PDF | Hace falta para corregir una oferta ya enviada sin rehacerla. |
| Generar el contrato en PDF con las partes que dependen del encargo y un presupuesto simplificado, una línea por entregable | Es el final del recorrido y lo único que recibe el cliente. |
| El PDF sale firmado con una imagen PNG de la firma que aporta el diseñador | Si no, queda un paso manual después de exportar. |
| Listas de entregables, especificaciones y órdenes de trabajo con sus tarifas, ya cargadas con el contenido actual | Para elegir de una lista hace falta que la lista exista, pero no hace falta mantenerla. |

### Fuera

| Candidato | Por qué queda fuera |
|---|---|
| Precio unitario por entregable | Es un segundo modo de precio y duplica una parte del MVP. Queda para el futuro. |
| Entradas del presupuesto que no son entregables (maqueta 3D, modelado de mobiliario) | Se aplaza a propósito, aunque se usan hoy. Su coste se reparte en los entregables. |
| Gestionar las listas desde la herramienta (crear, editar, borrar) | Mantener las listas no forma parte del recorrido. |
| Exportar el presupuesto privado a hoja de cálculo | Ya se ve en la pantalla. |
| Exportar el contrato a .odt | El recorrido termina en el PDF. |
| Historial de versiones de un contrato exportado | Basta con volver a exportar. Nada en el recorrido necesita comparar versiones. |
| Registro de clientes reutilizable | Con unos 4 encargos al año, volver a escribir el nombre no cuesta nada. |
| Búsquedas de encargos | Con tan poco volumen no hacen falta. |
| Seguimiento después del envío (estados, firma, cobros, horas reales) | El recorrido acaba al enviar el PDF. Queda para el futuro. |
| Parámetros modificables (horas por día, días de validez, costes fijos) | Valores fijos bastan, y los costes fijos están a cero. |
| Cualquier acceso para clientes o terceros | La herramienta es personal y privada. |

## Lo que se sabe y lo que se supone

- **Sabido:** 3DMagister es un negocio ficticio, pero los encargos de ejemplo se
  estimaron y se hicieron de verdad (lo dice el diseñador).
- **Sabido:** hubo unos 11 contratos entre 2021 y 2024, unos 4 al año (registro de
  contratos en `docs/flujo actual/`).
- **Sabido:** el dolor está en el proceso que rodea a la estimación, no en estimar
  (lo dice el diseñador).
- **Sabido:** el MVP tiene que recortarse mucho por el plazo del máster. El uso real
  no tiene prisa.
- **Sabido:** el MVP todavía no se usará con clientes reales, porque le faltan las
  entradas del presupuesto que no son entregables.
- **Supuesto:** el número de contrato y la fecha de validez del presupuesto (+30 días)
  se generan solos.
- **Supuesto:** el plazo de realización sale de las horas estimadas, a 8 horas por día
  redondeando hacia arriba.
- **Supuesto:** IVA del 21 %, anticipo del 50 %, 3 cambios gratuitos y condiciones
  generales fijas.
- **Supuesto:** los datos del diseñador (nombre, email, IBAN) son fijos en el contrato.

## Preguntas abiertas

- **Dónde se ejecuta:** en el ordenador personal Linux (por ejemplo, con Docker) o en
  un servidor propio con acceso web; se elegirá lo que más simplifique. Queda para
  fases técnicas.
