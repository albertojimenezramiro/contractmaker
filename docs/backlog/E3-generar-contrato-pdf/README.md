# E3 · Generar el contrato en PDF firmado

**Resultado:** del encargo sale el contrato en PDF, completo, firmado y listo para
enviar.
**Jobs:** JTBD-1, JTBD-2
**Depende de:** E2
**Terminada cuando:** con un encargo no urgente completo, el diseñador genera el PDF, que
queda en el directorio de salida como «<número> - <cliente>.pdf», con los datos del
encargo, sus entregables y su documentación, el presupuesto simplificado, la fecha y la
validez, y la firma de ejemplo; si al encargo le falta algo, no se genera y se indica
qué falta. (recorrido: genero el contrato en PDF, firmado y listo para enviar)

| Origen | Elementos |
|---|---|
| Alcance | Generar el contrato en PDF (Must); Firma en el PDF (Must) |
| RF | RF-22, RF-23, RF-24, RF-25, RF-26, RF-28, RF-29, RF-30, RF-33, RF-34, RF-36, RF-40 (bloqueo al generar) |
| RNF | RNF-4; RNF-5 (generar) |

**Comprobación técnica que viene de I0:** un PDF generado de madrugada (entre las 00:00 y
las 02:00, hora de España) lleva la fecha de España y queda del usuario del equipo
(ADR-0015). I0 no genera PDF porque cómo se genera lo decide D-11.

## Pendiente de I0

- Hoy cualquier `firma.png` se acepta como firma, aunque esté vacía o no sea una imagen
  (`_read_signature` en `contractmaker/configuration/loader.py`). Al generar el PDF,
  comprobar que la firma es una imagen PNG que se puede usar y, si no, no generar el
  contrato y decir en castellano qué pasa con `firma.png` (RF-30, RNF-10). Viene de AR-6
  de la revisión adversarial de I0-T2.

## Pendiente de E1-H2

- La fecha del último PDF solo existe en el dominio: E1-H2 no la guarda, porque hasta E3
  ningún encargo tiene PDF. Al generar el PDF, el encargo debe quedarse con esa fecha, y
  el repositorio, guardarla y recuperarla con su migración (C-DAT-1). Si no se guarda, la
  lista la mostraría mientras la herramienta siga abierta, porque usa el encargo que
  tiene cargado, y volvería a «sin generar» al reiniciarla: hay que comprobar la fecha
  con un repositorio nuevo sobre la misma base de datos. Al guardarla, comprobar en la
  lista que una fecha real se ve como «dd/mm/aaaa» (RF-5), que E1-H2 no pudo probar.

## Pendiente de E1-H3

- La página del encargo deja editar el cliente y el proyecto aunque el encargo tenga «PDF
  generado»: el cambio se pierde sin avisar. Hoy no puede pasar, porque ningún encargo
  llega a ese estado. Desde que se genere el primer PDF, los campos de la página tienen
  que ir en solo lectura (guía de interfaz, §5; RF-40). Viene de AR-1 de la revisión
  adversarial de E1-H3.T2.

## Pendiente de E1-H4

- Con «PDF generado», los entregables no se pueden añadir, quitar ni anotar desde la
  página. Hoy los botones y el campo de la nota seguirían ahí: el encargo rechaza el
  cambio, pero la página no dice nada. No puede pasar, porque ningún encargo llega a ese
  estado. Desde que se genere el primer PDF, la página no muestra los botones de añadir y
  quitar, ni el desplegable de tipos, y la nota va en solo lectura (guía de interfaz, §5;
  RF-40).

## Pendiente de E1-H5

- Con «PDF generado», la documentación no se puede añadir ni quitar desde la página. Hoy
  las casillas seguirían activas: el encargo rechaza el cambio, pero la página no dice
  nada, y la casilla quedaría distinta de lo que pide el encargo. No puede pasar, porque
  ningún encargo llega a ese estado. Desde que se genere el primer PDF, las casillas van en
  solo lectura (guía de interfaz, §5; RF-40).

## Pendiente de E2-H1

- Con «PDF generado», las horas de las órdenes no se pueden escribir desde la página. Hoy
  los campos de horas seguirían activos: el encargo rechaza el cambio con `JobLockedError`,
  que la fila no captura, y la página muestra lo que se escribió sin decir nada. No puede
  pasar, porque ningún encargo llega a ese estado. Desde que se genere el primer PDF, los
  campos de horas de todos los entregables van en solo lectura (guía de interfaz, §5;
  RF-40). Viene de la revisión adversarial de E2-H1.T4.

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E3-H1 · Generar el contrato de un encargo](E3-H1-generar-el-contrato-de-un-encargo.md) | E2-H4 |
| 2 | [E3-H2 · Detallar el precio en el contrato](E3-H2-detallar-el-precio-en-el-contrato.md) | E3-H1 |
| 3 | [E3-H3 · Tener el contrato ya firmado](E3-H3-tener-el-contrato-ya-firmado.md) | E3-H1 |
