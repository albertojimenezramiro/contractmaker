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

- Desde E2-H1 las órdenes se fijan en el encargo con su descripción y su tarifa (RF-39): las
  toma del catálogo al entrar y las conserva mientras algún entregable las tenga. Por eso la
  aceptación de RF-42 (si ningún otro entregable del encargo tenía la orden quitada, al
  volver a añadirla toma la tarifa del catálogo) ya se distingue de no hacer nada, pero
  sigue sin estar en E2-H2: recogerla en los criterios de E2-H2.
