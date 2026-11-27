# ADR-0003 · Un solo proceso, con la interfaz dirigida desde el servidor y capas separadas

**Fecha:** 27/11/2026 · **Estado:** Aceptado · **Decisión:** D-3 · **Nivel:** Fundacional

## Contexto

Con la aplicación web local decidida (ADR-0002), hay que decidir cómo se reparten la
interfaz, la lógica del dominio y el guardado, y en cuántos procesos. Condiciona el
lenguaje y framework (D-4) y la persistencia (D-5).

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — código en clases con responsabilidades
separadas; F-3 — el equipo domina Python y C++ con Qt/QML; F-4 — Docker en local, en
marcha en 15 minutos o menos; F-5 — que se pueda probar bien; F-10 — cada cambio se
guarda solo; F-11 — recalcular en 1 segundo o menos; F-12 — escala pequeña. F-6 pesa
poco: todas las opciones exponen un solo puerto en `127.0.0.1`.
Decisiones previas que limitan: ADR-0001 — imagen Docker local, sin servicios externos;
ADR-0002 — aplicación web local, abierta en el navegador del equipo.
Condiciones que debe respetar: D-10 — probar los cálculos y el contrato sin la interfaz;
D-11 — generar el PDF en local, dentro del contenedor; D-5, D-6, D-7 y D-12 — que sigan
abiertas.

## Opciones consideradas

En las tres, el núcleo del dominio (cálculos, plazos, numeración y montaje del contrato)
iría en un módulo propio, sin dependencias de la interfaz ni del guardado.

### A. Un solo proceso, con la interfaz dirigida desde el servidor

La lógica de la interfaz corre en el servidor; el navegador muestra y envía eventos, y
cada cambio en un campo llega al servidor al momento.

- **A favor:** F-1 y F-3, una sola base de código en Python; F-10, cada cambio llega al
  servidor al confirmarse; F-11, todo es local y los recálculos son pequeños; F-12,
  proporcionada a un usuario y 500 encargos.
- **En contra:** F-2, riesgo de atarse al framework de interfaz, que se compensa
  aislando el núcleo del dominio.

### B. Servidor con API e interfaz propia en el navegador

- **A favor:** F-2, la API se podría reutilizar si llegaran otros clientes.
- **En contra:** F-1, dos bases de código, el contrato de la API entre ellas y un paso
  de construcción más; F-3, exige un lenguaje de interfaz que el equipo no ha declarado
  dominar; F-4, el contenedor tendría que construir también la interfaz; F-12, es una
  separación pensada para una escala que no se pide.

### C. Un solo proceso que sirve páginas

- **A favor:** F-3, Python con plantillas; F-12, proporcionada.
- **En contra:** F-1, F-10 y F-11, para guardar cada cambio y ver los totales al momento
  hacen falta actualizaciones parciales añadidas al modelo de páginas.

## Decisión

A: un solo proceso, con la interfaz dirigida desde el servidor. El motivo principal son
F-1 y F-3: una sola base de código en Python es lo más rápido para una persona con
plazo, y encaja con guardar y recalcular cada cambio (F-10, F-11).

Dentro del proceso, el código se organiza en clases con responsabilidades separadas
(F-16, F-2):

- **Dominio:** cálculos, plazos, numeración y montaje del contrato. No depende de la
  interfaz ni de la persistencia.
- **Persistencia:** detrás de una interfaz que el dominio usa sin saber cómo se guarda
  (por ejemplo, «guarda este encargo» o «dame la lista de encargos»).
- **Interfaz:** compuesta por componentes reutilizables, cada uno una clase aislada; una
  vista se forma juntando objetos de esas clases. No se escriben scripts que programan
  pantallas enteras, la lección del diseñador con proyectos anteriores.

## Consecuencias

- **Buenas:** una sola base de código y un solo lenguaje; los cálculos y el contrato se
  prueban sin la interfaz; si algún día hace falta una API, se monta sobre el núcleo del
  dominio sin rehacerlo; las vistas se mantienen y reutilizan por componentes.
- **Malas:** la interfaz queda ligada al framework que se elija en D-4; cambiarlo
  obligaría a rehacer la capa de interfaz, aunque no el dominio ni la persistencia.
  Mantener la separación en capas exige disciplina con un framework que permita
  mezclarlas.
- **Sobre las decisiones aplazadas:**
  - D-4: tiene que respetar tres condiciones: dirigir la interfaz desde el servidor en
    un solo proceso, con eventos por campo y actualización parcial de lo que se ve;
    construir la interfaz con clases de componentes reutilizables que se componen en
    vistas; y probar la interfaz de forma automática.
  - D-5: el dominio no puede depender del mecanismo de persistencia.
  - D-10: la primera parte de su condición (probar cálculos y contrato sin la interfaz)
    queda garantizada por el núcleo aislado; la segunda (interfaz automatizable) pasa a
    D-4.
  - D-6, D-7, D-11 y D-12 quedan abiertas.

## Qué haría cambiar la decisión

Que el PRD añada un segundo consumidor de los datos, como acceso de clientes o una API
para terceros, que hoy excluye el no-alcance; o que el framework elegido en D-4 no
consiga recalcular en 1 segundo o menos (RNF-5) o guardar cada cambio confirmado (RNF-7)
en su prueba de concepto.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Nada específico: son estilos de arquitectura, sin versión. Las capacidades decisivas (eventos por campo, actualización parcial, componentes en clases, pruebas automáticas de la interfaz) dependen del framework y se verifican en D-4 | — | 27/11/2026 |

- **No comprobado:** que algún candidato de D-4 cumpla las tres condiciones; se
  comprueba en su documentación oficial y en la prueba de concepto de D-4.
