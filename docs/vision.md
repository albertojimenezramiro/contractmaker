# ContractMaker — Visión

> Este documento es solo una tormenta de ideas sin validar. Nada de aquí es un 
> requisito: una idea entra en el producto solo si pasa por el borrador de alcance
> o el PRD. Si este documento choca con cualquier otro, manda el otro.

## Introducción - 3DMagister

3DMagister es la marca personal para un negocio ficticio de venta de servicios de renderización 
arquitectónica: principalmente imágenes renderizadas.

Actualmente, el proceso para crear el presupuesto y contrato para un posible cliente es muy
tedioso e involucra varios documentos de texto y de hoja de cálculo, muchos pasos y tener que
construir un documento de texto a base de copiar y pegar trozos desde otros documentos.

## Idea difusa

Quiero que ContractMaker me permita registrar los datos del cliente, estimar los trabajos a realizar,
las horas que me llevarán, crear el presupuesto y el contrato de forma profesional, en un flujo
unificado de trabajo, de forma mucho más bonita, limpia y simple, que me ahorre tiempo y sin tener que
andar enredando con documentos de texto, copiando trozos de un sitio a otro; y sin necesitar un 
documento adicional de instrucciones con el paso a paso del proceso.

## Tormenta de ideas - pendientes de pensar

### General

- El contrato saldrá directamente en pdf.
- El contrato, además de en pdf, puede salir también en formato de texto .odt si el usuario explícitamente lo quiere.

### Clientes

Son las empresas o las personas que solicitan y pagan el servicio. Solo guardamos el nombre completo.

### Proyectos

Un encargo de un cliente nuevo o existente. Lleva asociado un contrato y un presupuesto.

- ver todos los proyectos.
- Hacer búsquedas.
- Crear proyecto nuevo
  - eligiendo un cliente ya existente o creando un cliente nuevo también.
  - se crea un presupuesto vacío.
  - se registran los entregables de los que consta el proyecto.
  - se registran las especificaciones de proyecto necesarias a aportar por el cliente.
  - opcionalmente se indica si el proyecto va con urgencia.
  - se crea el contrato automáticamente, cuyo contenido se adapta a lo registrado en el proyecto.
  - El proyecto distingue si está contratado, si está pendiente de presentar oferta al cliente o si se presentó 
    oferta y está pendiente de firmar y contratar.
  - Permite registrar una fecha de comienzo de trabajo. La duración sale del presupuesto.

### Órdenes de trabajo

Son los tipos de tareas que se pueden realizar como parte del trabajo. Según el producto pedido, requiere diferentes
órdenes de trabajo.

- Tienen relación padre-hijo, solo dos niveles. Esto para crear categorías de trabajo. No se puede trabajar en una categoría
  padre.
- Permitir crear las órdenes de trabajo para usar de forma global. Cada una con una descripción, un código y un precio 
  por hora (solo las órdenes hijas) o precio unitario (solo las órdenes padre).
- Permitir editarlas y borrarlas.

### Entregables

Son los productos por los que el cliente paga; el diseñador los crea y se los entregará al cliente al final del servicio.

- La herramienta permite registrar los posibles tipos de entregable que tiene el negocio. Son una descripción solamente,
  y se les asocia también una orden de trabajo padre.
- Se deben poder editar.
- Cada tipo de entregable puede llevar opcionalmente un precio unitario.

### Especificaciones de proyecto

Son los diferentes tipos de información, planos o esquemas que debe proporcionar el cliente para poder comenzar el trabajo,
que especifican el proyecto y los productos a realizar. Dependen de qué productos pertenecen al encargo. Son simplemente
una descripción.

- Permitir crear, editar y borrar especificaciones de proyecto.

### Presupuestos

Un presupuesto es la hoja de precio del servicio, mostrando lo que cuesta cada servicio, la estimación de tiempo del proyecto,
importe total y desglose de IVA.

- Tiene una entrada por cada entregable del proyecto.
- puede tener entradas adicionales que se deben cotizar en el precio, pero que no corresponden a entregables para el cliente.
- Permite crear entradas adicionales.
- En cada entrada permite asociar órdenes de trabajo hijas.
- Los costes fijos tienen en cuenta que el mes tiene 22 días laborables. Este número puede ser un parámetro modificable.
- Cada día tiene 8 horas de trabajo; este número puede ser modificable globalmente.
- el plazo de cambios normalmente es de 2 * plazo de realización, salvo en proyectos con la cláusula de urgencia.

### Contratos

El contrato es el documento final con las condiciones particulares y las condiciones generales de la prestación del servicio.
Casi todo el contrato es estático, pero tiene algunas partes dinámicas que dependen del proyecto.

- Muestra la lista con los entregables acordados en el proyecto, en su sección correspondiente.
- Muestra la lista con las especificaciones de proyecto necesarias, en su sección correspondiente.
- Muestra las cláusulas de urgencias si el proyecto es urgente.
- Muestra otros parámetros como la fecha de comienzo, el plazo de cambios o el plazo de realización.
- muestra una tabla simplificada con el presupuesto, donde solo salen las entradas de los entregables, no las órdenes de trabajo 
  añadidas. El precio es un agregado.
- Se puede exportar en formato PDF.
- La validez de un contrato desde que se envía es de 30 días; este número puede ser un parámetro modificable globalmente.

