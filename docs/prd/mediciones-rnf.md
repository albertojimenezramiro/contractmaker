# Mediciones de los RNF

Registro de las mediciones manuales de los requisitos no funcionales. ADR-0010 deja fuera
de los tests las que piden una persona, un dispositivo o una revisión visual: se miden
como dice el PRD y se anotan aquí, con la fecha y el resultado de cada una. Las
mediciones de M-1, M-2 y RNF-2, que salen de preparar ofertas, están en
[mediciones-metricas.md](mediciones-metricas.md).

Las reglas son las del PRD. Si este documento y el PRD discrepan, manda el PRD.

## Cómo se anota

- Cada medición es una fila con la fecha, la condición concreta (equipo, navegador y
  commit de la herramienta), el resultado y si cumple el umbral.
- Las filas no se borran: si una medición se repite, se añade otra fila.
- Si una medición no cumple, se aplica el disparador del ADR que la pide y se anota qué
  se hizo.

## RNF-4 — Presentación del PDF

- **Métrica:** número de defectos de maquetación: el presupuesto partido entre dos
  páginas, el apartado «Conformidad» (su título, su texto, la firma y los nombres del
  cliente y del diseñador) partido entre dos páginas, texto fuera de los márgenes, o un
  título de cláusula solo al final de una página.
- **Umbral:** 0.
- **Condición:** encargos de 1 a 10 entregables, con notas de hasta 140 caracteres.
- **Cómo se mide:** revisión visual de las páginas, además de los tests de maquetación
  (ADR-0023).
- **Cuándo:** en E3, con el contrato completo y firmado.

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|
| 24/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e3/e3-h3-signed-contract` (`9cb6a7b`) arrancada con `start.sh`, configuración de ejemplo; 10 encargos de 1 a 10 entregables, todos con notas de 140 caracteres, toda la documentación y nombres largos de cliente y de proyecto, cargados con un script de un solo uso y generados desde la página. Las páginas de los PDF se revisan como imágenes. La revisión la hace el agente | 0 defectos en los 10 contratos, de 8 páginas cada uno: el presupuesto y «Conformidad» están enteros, no hay texto fuera de los márgenes y ningún título de cláusula queda solo al final de una página | Sí |

## RNF-5 — Rapidez de respuesta

- **Métrica:** tiempo desde que se confirma un cambio hasta que se ven los totales
  actualizados, y tiempo hasta tener el PDF.
- **Umbral:** 1 segundo o menos para recalcular y 10 segundos o menos para generar el PDF.
- **Condición:** un encargo con 10 entregables y 12 órdenes en cada uno.
- **Cómo se mide:** con cronómetro, en la máquina donde se ejecute.
- **Cuándo:** el recálculo, con las horas de E2-H1, que son el primer cambio que mueve un
  importe; se repite cuando E2-H3 sume los importes en el total del encargo. El PDF, cuando
  exista.

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|
| 21/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e2/e2-h1-estimate-default-work-orders` (`4316ab3`) arrancada con `start.sh`, Google Chrome 156 sin interfaz, ventana de 1366 × 768; un encargo con 10 entregables «Perspectiva peatonal interior», cada uno con sus 12 órdenes de trabajo y 1,50 horas en cada una (120 líneas), cargado con un script de un solo uso. Se escribe en el campo de la 140-110, se sale de él con la tecla Tab, y se mide, con el reloj de la página, hasta el segundo fotograma pintado después de que el importe del entregable muestra el total nuevo | De 62 a 95 ms en 13 medidas, en el primer entregable, en el último y en uno del medio. Los importes de la pantalla y las horas guardadas coinciden con lo escrito. Mide el recálculo de las horas de una orden, que es lo que hay en E2-H1: el total del encargo y el PDF aún no existen | Sí, el recálculo |
| 22/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e2/e2-h2-adjust-work-orders` (`27be334`) arrancada con `start.sh`, Google Chrome 156 sin interfaz, ventana de 1366 × 768; un encargo con 10 entregables «Perspectiva peatonal interior», cada uno con sus 12 órdenes de trabajo y 1,50 horas en cada una (120 líneas), cargado con un script de un solo uso. Se elige una orden en el desplegable de un entregable, se pulsa «Añadir orden» y se mide, con el reloj de la página, desde el clic hasta el segundo fotograma pintado después de que aparece la fila nueva | De 81 a 162 ms en 13 medidas, en el primer entregable, en el último y en uno del medio, hasta 133 líneas. La primera fue la de 162 ms. La orden entra sin horas, así que ningún importe cambia: mide lo que tarda en verse la orden añadida | Sí, añadir una orden |
| 22/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e2/e2-h3-know-job-price` (`c714b34`) arrancada con `start.sh`, Google Chrome 156 sin interfaz, ventana de 1366 × 768; un encargo con 10 entregables «Perspectiva peatonal interior», cada uno con sus 12 órdenes de trabajo y 1,50 horas en cada una (120 líneas), cargado con un script de un solo uso. Se cambian las horas de la 140-110, se sale del campo con la tecla Tab y se mide, con el reloj de la página, desde que el campo pierde el foco hasta el segundo fotograma pintado después de que se ve el total nuevo del encargo | De 89 a 133 ms en 13 medidas, en el primer entregable, en el último y en uno del medio. Es el recálculo con el total del encargo; el PDF aún no existe | Sí, el recálculo |
| 22/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e2/e2-h4-know-job-deadlines` (`9224a5b`) arrancada con `start.sh`, Google Chrome 156 sin interfaz, ventana de 1366 × 768; un encargo con 10 entregables «Perspectiva peatonal interior», cada uno con sus 12 órdenes de trabajo y 1,50 horas en cada una (120 líneas), cargado con un script de un solo uso. Se cambian las horas de la 140-110, se sale del campo con la tecla Tab y se mide, con el reloj de la página, desde que el campo pierde el foco hasta el segundo fotograma pintado después de que se ven el total de horas y los plazos nuevos | De 76 a 116 ms en 13 medidas, en el primer entregable, en el último y en uno del medio | Sí, el recálculo |
| 24/12/2026 | Equipo del diseñador (Linux, 12 núcleos, con una carga media de unos 12 por otros tests que corrían a la vez), herramienta de la rama `e3/e3-h3-signed-contract` (`9cb6a7b`) arrancada con `start.sh`, Google Chrome 156 sin interfaz, ventana de 1366 × 768; 7 encargos con 10 entregables de los tipos del catálogo, cada uno con 12 órdenes de trabajo y 1,50 horas en cada una (120 líneas) y con su nota, cargados con un script de un solo uso. Se pulsa «Generar contrato» y se mide desde el clic hasta que el PDF está en el directorio de salida y hasta que se ve el aviso «PDF generado» | El PDF está en el directorio de salida entre 1,95 y 2,43 s en 7 generaciones, la primera de ellas, la más lenta, con la herramienta recién arrancada. El aviso se ve entre 2,81 y 3,50 s | Sí, el PDF |
| 25/12/2026 | Equipo del diseñador (Linux, 12 núcleos, con una carga media de 1), herramienta de la rama `e4/e4-h1-price-urgent-job` (`bc0f557`) arrancada con `start.sh`, Google Chrome 156 sin interfaz, ventana de 1366 × 768; un encargo con 10 entregables «Perspectiva peatonal interior», cada uno con sus 12 órdenes de trabajo y 1,50 horas en cada una (120 líneas), cargado con un script de un solo uso. Se pulsa la casilla «Urgente» y se mide, con el reloj de la página, desde el clic hasta el segundo fotograma pintado después de que se ven los importes y los plazos nuevos | Al marcar, de 79 a 170 ms en 13 medidas, la primera la más lenta; al desmarcar, de 76 a 126 ms en 13 medidas | Sí, el recálculo |

## RNF-6 — Capacidad de la lista

- **Métrica:** tiempo hasta ver la lista de encargos completa.
- **Umbral:** 2 segundos o menos.
- **Condición:** 500 encargos.
- **Cómo se mide:** con cronómetro y 500 encargos de prueba cargados.
- **Cuándo:** en I0, con la lista mínima, sin importes. Se repite cuando E2 añada el
  total de cada encargo a la lista (ADR-0016).

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|
| 11/12/2026 | Equipo del diseñador (Linux), herramienta de `main` (`6a2a3e0`) arrancada con `start.sh`, Google Chrome 156 sin interfaz con la caché vacía; 500 encargos de prueba (del 20260001 al 20260500) cargados con un script de un solo uso; la lista muestra número, cliente y estado, sin importes | Desde que se pide la página hasta que está pintada la última fila: 415, 432 y 415 ms. Sin encargos, la misma página tarda unos 335 ms. Dónde se va el tiempo: unos 250 ms en cargar el JavaScript de la interfaz, igual con o sin encargos; unos 85 ms en enviar y pintar las 500 filas; alrededor de 1 ms en leerlas de SQLite y montarlas | Sí |
| 18/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e1/e1-h2-job-list` (`1db5d10`) arrancada con `start.sh`, Google Chrome 156 sin interfaz con la caché vacía, ventana de 1366 × 768; 500 encargos de prueba (del 20260001 al 20260500, con cliente y proyecto) cargados con un script de un solo uso; la lista muestra sus seis datos, con un importe total de 0,00 € porque aún no hay entregables | Desde que se pide la página hasta que está pintada la última fila: 536, 523 y 492 ms. Sin desplazamiento virtual | Sí |
| 20/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e1/e1-h4-choose-deliverables` (`c1dc0cd`) arrancada con `start.sh`, Google Chrome 156 sin interfaz con la caché vacía, ventana de 1366 × 768; 500 encargos de prueba (del 20260001 al 20260500, con cliente, proyecto y fecha de comienzo) con 10 entregables cada uno, todos con una nota de 140 caracteres, cargados con un script de un solo uso; la lista muestra sus seis datos, con un importe total de 0,00 € porque los entregables aún no tienen órdenes de trabajo | Desde que se pide la página hasta que está pintada la última fila: 820, 804 y 804 ms. Con los mismos 500 encargos sin entregables, medidos igual: 774, 787 y 771 ms. Leerlos de SQLite y montarlos lleva unos 13 ms con entregables y unos 2 ms sin ellos. Sin desplazamiento virtual | Sí |
| 20/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e1/e1-h5-choose-documents` (`c2ea881`) arrancada con `start.sh`, Google Chrome 156 sin interfaz con la caché vacía, ventana de 1366 × 768; 500 encargos de prueba (del 20260001 al 20260500, con cliente, proyecto y fecha de comienzo) con 10 entregables cada uno, todos con una nota de 140 caracteres, y 6 documentos de unos 250 caracteres, cargados con un script de un solo uso; la lista muestra sus seis datos, con un importe total de 0,00 € | Desde que se pide la página hasta que está pintada la última fila: 752, 734 y 711 ms. Con los mismos 500 encargos sin documentación, medidos igual: 697, 695 y 725 ms. Leerlos de SQLite y montarlos lleva unos 20 ms con documentación y unos 11 ms sin ella. Sin desplazamiento virtual | Sí |
| 21/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e2/e2-h1-estimate-default-work-orders` (`2dd6802`) arrancada con `start.sh`, Google Chrome 156 sin interfaz con la caché vacía, ventana de 1366 × 768; 500 encargos de prueba (del 20260001 al 20260500, con cliente, proyecto y fecha de comienzo) con 10 entregables cada uno, todos con una nota de 140 caracteres y sus 12 órdenes de trabajo con 1,50 horas en cada una (60.000 líneas), cargados con un script de un solo uso; la lista muestra sus seis datos, con un importe total de 0,00 € porque `job_total` aún no suma las líneas | Desde que se pide la página hasta que está pintada la última fila: 1147, 1098 y 1115 ms. Con los mismos 500 encargos y entregables sin órdenes, medidos igual: 714, 716 y 701 ms. Leerlos de SQLite y montarlos lleva unos 350 ms con las órdenes y unos 18 ms sin ellas. No incluye el coste de calcular el total de cada encargo: E2-H3 tiene que repetir la medición con el total real. Sin desplazamiento virtual | Sí |
| 22/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e2/e2-h3-know-job-price` (`40a01ab`) arrancada con `start.sh`, Google Chrome 156 sin interfaz con la caché vacía, ventana de 1366 × 768; 500 encargos de prueba (del 20260001 al 20260500, con cliente, proyecto y fecha de comienzo) con 10 entregables «Perspectiva peatonal interior» cada uno, sin nota, y sus 12 órdenes de trabajo con 1,50 horas en cada una (60.000 líneas), cargados con un script de un solo uso; la lista muestra sus seis datos, con el importe total que calcula el dominio (4.120,05 € en cada encargo) | Desde que se pide la página hasta el segundo fotograma pintado después de la última fila: 1257, 1194 y 1186 ms. Sin desplazamiento virtual | Sí |

## RNF-8 — Sin acceso desde internet

- **Métrica:** intentos de abrir la herramienta desde fuera de la red local del
  diseñador que lo consiguen.
- **Umbral:** 0.
- **Condición:** la herramienta arrancada de la forma documentada en el equipo del
  diseñador.
- **Cómo se mide:** con la herramienta arrancada, intentar abrirla desde un dispositivo
  fuera de la red local, por ejemplo un móvil con datos móviles.

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|
| 12/12/2026 | Equipo del diseñador (Linux), herramienta de `main` (`6a2a3e0`) arrancada con `start.sh`; móvil Pixel 10a con Firefox | Con datos móviles, sin wifi: no carga ni por la IP pública ni por la IP local del equipo. Con el wifi de la misma red: tampoco carga por la IP local. En el equipo, el puerto 8080 solo escucha en `127.0.0.1` (ADR-0013) | Sí: 0 accesos desde fuera de la red local |

## RNF-10 — Idioma y formatos

- **Métrica:** textos y formatos que no están en castellano o en formato español.
- **Umbral:** 0. La interfaz y el contrato van en castellano, los importes como
  «1.234,56 €» y las fechas como «dd/mm/aaaa».
- **Condición:** toda la interfaz y todo el PDF.
- **Cómo se mide:** revisión visual.
- **Cuándo:** en I0, la regla de ADR-0010 de que ningún campo depende del idioma del
  navegador, con una prueba de concepto y un navegador en inglés, porque la pantalla de
  I0 no tiene campos de números ni de fechas. La revisión de toda la interfaz y del PDF,
  en E1 a E3.

| Fecha | Condición | Resultado | Cumple |
|---|---|---|---|
| 11/12/2026 | Equipo del diseñador (Linux), Google Chrome 156 sin interfaz en inglés (`navigator.language` = `en-US`), NiceGUI 4.1; prueba de concepto de la rama `poc/i0-t3-formatos` (`00eeb2f`) | «0,2» se interpreta como 0,2 y «25/12/2026» como el 25 de diciembre de 2026; los campos son de texto, no numéricos ni de fecha del navegador. El calendario sale en castellano, con la semana empezando en lunes, tanto con `language="es"` en `ui.run`, como el producto, como con `locale` pasado con `.props()`. Capturas en [mediciones/rnf-10](mediciones/rnf-10/). | Sí, la regla de ADR-0010 |
| 24/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e3/e3-h3-signed-contract` (`9cb6a7b`) arrancada con `start.sh`, configuración de ejemplo; los 10 contratos de la revisión de RNF-4 de esta fecha, de 1 a 10 entregables. Se revisan los textos y los formatos del PDF. La revisión la hace el agente | 0 textos o formatos fuera del castellano o del formato español: importes como «4.120,05 €» y fechas como «11/01/2027». «• - Anticipo», con viñeta y guion, y «clausula», sin tilde, en «Descripción del servicio», son copia literal de la plantilla y del contrato 20240024 | Sí, el PDF |
| 24/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `e3/e3-h3-signed-contract` (`b05ab98`) arrancada con `start.sh`, configuración de ejemplo, Google Chrome 156 sin interfaz en inglés (`navigator.language` = `en-US`), ventana de 1366 × 768. Se recorren la lista, el encargo y sus desplegables, diálogo, calendario, avisos, errores de campo, direcciones que no existen y la conexión perdida; los estados de fallo y el modo de demostración, en el catálogo de estados. La revisión la hace el agente. No incluye los mensajes del terminal | 2 textos o formatos fuera del castellano o del formato español: la página de error de NiceGUI en una dirección que no existe («This page doesn't exist.») y la cabecera del calendario («Vie, Dic 25»). El resto, 0 | No, la interfaz |
| 25/12/2026 | Equipo del diseñador (Linux), herramienta de la rama `fix/rnf-10-interface-texts` (`51da727`) arrancada con `start.sh`, configuración de ejemplo, Google Chrome 156 sin interfaz en inglés (`navigator.language` = `en-US`), ventana de 1366 × 768. Se revisa lo que cambia el arreglo de los 2 hallazgos del 24/12/2026: direcciones que no existen, una página que falla y el calendario; también en el catálogo de estados. La revisión la hace el agente | 0 textos o formatos fuera del castellano o del formato español: «Esta página no existe.», «No se ha podido mostrar la página» y el calendario sin cabecera, con el campo como «25/12/2026» | Sí, la interfaz |

- La cabecera del calendario de Quasar pone «Vie, Dic 25», con el mes antes del día,
  aunque los nombres estén en castellano. Por eso el calendario no la muestra
  (`minimal`), desde el arreglo del 25/12/2026.
- Con `language="es"` basta para el calendario. La vía de `.props()`, que ADR-0010
  dejaba «No comprobado», también funciona, pero no hace falta.
