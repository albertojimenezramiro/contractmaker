# E5 · Corregir una oferta ya generada

**Resultado:** el encargo coincide siempre con su último PDF y se corrige sin rehacerlo.
**Jobs:** JTBD-2, JTBD-4
**Depende de:** E3
**Terminada cuando:** al generar el PDF, el encargo queda en «PDF generado» y no se puede
editar; el diseñador lo abre desde la lista, lo vuelve a poner en preparación, cambia
unas horas y genera de nuevo, y el PDF se sustituye; si se cambia una tarifa en el
catálogo, el encargo no varía. (recorrido: al generarlo, el encargo queda bloqueado; si
hay que corregirlo, lo vuelvo a poner en preparación, lo corrijo y lo genero de nuevo)

| Origen | Elementos |
|---|---|
| Alcance | Editar un encargo y volver a generar el PDF (Must); Bloquear el encargo al generar el PDF y volver a ponerlo en preparación (Must); Conservar en cada encargo los valores del catálogo (Must) |
| RF | RF-7, RF-23 (sustituir el PDF anterior), RF-31, RF-39, RF-40 |
| RNF | — |

## Pendiente de las historias de E3

- E3-H1 bloquea el encargo al generar el PDF y deja su página en solo lectura. E5 añade
  la vuelta a «en preparación» (RF-40).
- E3-H1 guarda el nombre del fichero generado (ADR-0023), pero no puede probar que se
  vuelve a generar. Los criterios de E5 tienen que comprobar que el PDF nuevo sustituye
  al anterior y que, si cambió el cliente, el antiguo se borra (RF-23).
- El aviso del encargo con PDF generado solo dice la fecha. E5 le añade «Para cambiar algo,
  vuelve a ponerlo en preparación.» y el botón «Poner en preparación» (guía de interfaz,
  §5).

## Pendiente antes de escribir los criterios

- Resolver [H-71](../../prd/hallazgos-prd.md) con `/product-definition:write-prd`: el PRD
  dice en RF-21 que las órdenes de un entregable van por código, y lo entregado en E2
  sigue el orden del catálogo. E5 comprueba qué pasa en un encargo cuando cambia el
  catálogo (RF-39), así que hay que saber antes cuál de los dos vale.
- Mientras se corrige el encargo, el PDF anterior sigue en el directorio de salida, pero
  alguien puede haberlo movido, renombrado o borrado. Generar de nuevo no debe fallar por
  eso, ni cuando el nombre es el mismo ni cuando cambió el cliente y toca borrar el
  antiguo (RF-23). Los criterios tienen que cubrirlo.

## Historias

En orden de entrega. El id no indica el orden.

| Orden | Historia | Depende de |
|---|---|---|
| 1 | [E5-H1 · Corregir una oferta ya generada](E5-H1-corregir-una-oferta-ya-generada.md) | E3-H1, E3-H2, E3-H3 |
