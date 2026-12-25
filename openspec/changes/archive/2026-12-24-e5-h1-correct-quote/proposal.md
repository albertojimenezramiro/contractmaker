# Proposal

## Why

Desde E3-H1, un encargo con «PDF generado» queda bloqueado y no hay forma de volver atrás: para corregir un
error o un cambio que pide el cliente hay que rehacer la oferta entera. La historia E5-H1
(`docs/backlog/E5-corregir-oferta/E5-H1-corregir-una-oferta-ya-generada.md`) pide devolverlo a «en preparación»,
corregirlo y obtener de nuevo su contrato (RF-7, RF-23, RF-31, RF-39, RF-40). Con ella termina E5.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E5-H1.T1 · Poner en preparación un encargo con PDF generado.** El aviso de la página pasa a decir «PDF
  generado el dd/mm/aaaa. Para cambiar algo, vuelve a ponerlo en preparación.» y lleva el botón «Poner en
  preparación», como dice la guía de interfaz (§5). Con una sola acción, sin confirmación, el encargo vuelve a
  «en preparación», se guarda y se puede editar entero. Si no se puede guardar, se avisa y sigue bloqueado.
- **E5-H1.T2 · Generar de nuevo el contrato corregido.** Se comprueba que el contrato nuevo lleva lo corregido y
  la fecha del día, que en el directorio de salida queda solo el último PDF del encargo y que, si no se puede
  generar, se conservan el anterior y las correcciones. El código ya llegó con E3-H1: se esperan solo tests.
- **E5-H1.T3 · Corregir un encargo después de cambiar los ficheros del diseñador.** El encargo conserva sus
  valores del catálogo aunque este cambie, y el contrato nuevo lleva los datos actuales del diseñador. Un test
  recorre la épica entera. Se esperan solo tests.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `jobs`: se añade volver a poner en preparación desde la página, el aviso si no se puede guardar y lo que pasa
  en otra ventana (RF-7, RF-40, RNF-7). Cambian el aviso de la página de un encargo con «PDF generado» y el que
  ve una ventana atrasada.
- `contracts`: se añade generar de nuevo el contrato corregido, que quede solo el último PDF, que un intento que
  no se puede completar no lo toque, y qué datos conserva y cuáles toma al día el contrato nuevo (RF-23,
  RF-31, RF-33, RF-39).

## Impact

- **Código modificado:** `open_jobs.py` (operación nueva), `ui/base.py` (`Notice` admite un botón),
  `ui/job_page.py`, un componente nuevo para el aviso y `dev/component_catalog.py`. El dominio no cambia:
  `Job.reopen` ya existe.
- **Datos y dependencias:** ninguno.
- **Tests existentes:** los que comprueban que la página bloqueada no tiene ninguna acción y el texto exacto de
  su aviso, también en `tests/browser`.
- **Documentación, con la aprobación del usuario:** el README de E5, que pierde «Pendiente de las historias de
  E3», y `docs/interfaz.md`, en las piezas base y los componentes.
- **Depende de:** E3-H1 y E3-H2, ya fusionadas. E3-H3, en curso en paralelo, solo impide cerrar T3.
- **Fuera de este cambio:** confirmar antes de poner en preparación; guardar versiones anteriores del PDF; marcar
  un encargo como urgente (E4) y ajustar lo negociado (E6).
