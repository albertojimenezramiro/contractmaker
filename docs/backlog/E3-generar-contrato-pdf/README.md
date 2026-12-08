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
| RF | RF-22, RF-23, RF-24, RF-25, RF-26, RF-28, RF-29, RF-30, RF-33, RF-34, RF-36 |
| RNF | RNF-4; RNF-5 (generar) |

**Comprobación técnica que viene de I0:** un PDF generado de madrugada (entre las 00:00 y
las 02:00, hora de España) lleva la fecha de España y queda del usuario del equipo
(ADR-0015). I0 no genera PDF porque cómo se genera lo decide D-11.
