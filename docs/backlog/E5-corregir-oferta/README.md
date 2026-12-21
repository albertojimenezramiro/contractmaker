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
| RF | RF-7, RF-31, RF-39, RF-40 |
| RNF | — |

## Pendiente de E2

- La aceptación de RF-42 dice que, si ningún otro entregable del encargo tenía la orden
  quitada, al volver a añadirla toma la tarifa del catálogo (RF-39). En E2 la tarifa de
  una orden es siempre la del catálogo, así que ese criterio no se distingue de no hacer
  nada y no está en E2-H2. Recogerlo en los criterios de la historia de E5 que fije la
  descripción y la tarifa de cada orden en el encargo (RF-39).
