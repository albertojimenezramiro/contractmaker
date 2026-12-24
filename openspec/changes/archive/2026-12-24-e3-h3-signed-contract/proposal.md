# Proposal

## Why

El contrato que generan E3-H1 y E3-H2 sale completo, pero sin firmar: el diseñador tendría que
abrir el PDF y pegar su firma antes de enviarlo, que es uno de los pasos a mano que la herramienta
quita. La historia E3-H3
(`docs/backlog/E3-generar-contrato-pdf/E3-H3-tener-el-contrato-ya-firmado.md`) pide que salga ya
firmado, que no se genere sin una firma que se pueda usar (RF-30, RF-33) y que el contrato completo
cumpla la presentación y el tiempo exigidos (RNF-4, RNF-5). Con ella termina E3.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E3-H3.T1 · No generar el contrato sin una firma válida.** Al arrancar se comprueba `firma.png`
  entera. Si falta, no es un PNG válido, es demasiado grande para que el PDF la incluya o está en grises
  de 16 bits, que se pintarían como una mancha negra o en blanco, la herramienta arranca y lo avisa, pero no genera ningún contrato: el
  aviso de la página lo dice junto con lo que le falte al encargo, y que después hay que reiniciar.
  Hoy se acepta cualquier fichero con ese nombre.
- **E3-H3.T2 · La firma en el apartado «Conformidad».** El contrato muestra la firma encima del
  nombre del diseñador, entera y con sus proporciones, sea cual sea su tamaño. El apartado entero va
  siempre en la misma página.
- **E3-H3.T3 · Medir el contrato completo y recorrer la épica.** Un test recorre el «Terminada
  cuando» de E3, y quedan registradas las mediciones de RNF-4, RNF-5 y RNF-10 sobre el contrato
  completo. No cambia el código de producción.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `contracts`: se añaden la firma en el contrato, no generarlo sin una firma válida, el apartado
  «Conformidad» en una sola página y el tiempo máximo para generarlo (RF-30, RF-33, RNF-4, RNF-5). La
  capability la crea el cambio `e3-h1-generate-contract`, que se archiva antes que este; ninguno de
  sus requisitos cambia.
- `configuration`: se añade que una `firma.png` propia que no es un PNG válido, o que está en grises de
  16 bits, se avisa al arrancar, sin impedir el arranque (RF-30, RF-33).

## Impact

- **Código nuevo:** `contractmaker/configuration/png.py`, que comprueba un PNG entero y si está en
  grises de 16 bits.
- **Código modificado:** `configuration/loader.py`, `domain/designer.py`, `domain/contract.py`,
  `open_jobs.py` y `main.py`; `ui/contract_generation.py`, que añade E3-H1.T5; `contract_pdf/`, con su
  plantilla y su CSS; y `dev/component_catalog.py`.
- **Datos y dependencias:** ninguno. El PNG se comprueba con la biblioteca estándar.
- **Documentación, con la aprobación del usuario:** el README de E3, que pierde la nota «Pendiente de
  I0»; `README.md`, donde dice qué pasa sin `firma.png`; `docs/interfaz.md`, con el estado nuevo del
  componente; y `docs/prd/mediciones-rnf.md`.
- **Depende de E3-H1 y de E3-H2:** la rama sale de `e3/e3-h2-price-breakdown`, que contiene E3-H1
  hasta T4 y el propose de E3-H2. T1 no puede empezar sin E3-H1.T6; T2 puede empezar ya, pero no
  cerrarse sin E3-H1.T5 y E3-H2.T1; T3 no puede empezar sin T2 y E3-H2.T1.
- **Fuera de este cambio:** los encargos urgentes (E4); volver a poner en preparación y volver a
  generar (E5); elegir o subir la firma desde la página; avisar de una firma cambiada sin reiniciar.
