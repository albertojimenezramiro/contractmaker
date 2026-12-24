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

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E3-H1 · Generar el contrato de un encargo](E3-H1-generar-el-contrato-de-un-encargo.md) | E2-H4 |
| 2 | [E3-H2 · Detallar el precio en el contrato](E3-H2-detallar-el-precio-en-el-contrato.md) | E3-H1 |
| 3 | [E3-H3 · Tener el contrato ya firmado](E3-H3-tener-el-contrato-ya-firmado.md) | E3-H1 |

> **Pendiente (Bug, RNF-10):** la página de error de las direcciones que no existen sale en
> inglés, y la cabecera del calendario pone el mes antes del día. Ver la medición del
> 24/12/2026 en [`mediciones-rnf.md`](../../prd/mediciones-rnf.md).
