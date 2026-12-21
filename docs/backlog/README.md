# Backlog del MVP

Épicas del MVP de *ContractMaker*, sacadas del [PRD](../prd/prd.md). Las épicas
organizan la entrega; lo que hace el producto lo dice el PRD, y si difieren, manda el
PRD.

## Orden de entrega

| Orden | Épica | Depende de | Pasos del recorrido |
|---|---|---|---|
| 0 | [I0 · Esqueleto andante (habilitador)](I0-esqueleto-andante/README.md) | — | Ninguno: prepara la estructura y valida las decisiones de arquitectura |
| 1 | [E1 · Crear un encargo y elegir lo que incluye](E1-crear-encargo/README.md) | I0 | Creo un encargo; elijo los entregables y la documentación |
| 2 | [I1 · Tests con navegador real (habilitador)](I1-tests-con-navegador-real/README.md) | I0 | Ninguno: prepara una capa de tests con navegador real (ADR-0021), antes de E2 |
| 3 | [E2 · Estimar el precio y el plazo de cada entregable](E2-estimar-precio-y-plazo/README.md) | E1 | Estimo cada entregable; reviso el desglose y los totales |
| 4 | [E3 · Generar el contrato en PDF firmado](E3-generar-contrato-pdf/README.md) | E2 | Genero el contrato en PDF, firmado y listo para enviar |
| 5 | [E5 · Corregir una oferta ya generada](E5-corregir-oferta/README.md) | E3 | El encargo queda bloqueado; lo vuelvo a poner en preparación, lo corrijo y lo genero de nuevo |
| 6 | [E4 · Preparar ofertas urgentes](E4-ofertas-urgentes/README.md) | E3 | Marco si es urgente |
| 7 | [E6 · Ajustar lo negociado con el cliente](E6-ajustar-lo-negociado/README.md) | E4 | Estimo; reviso el desglose; lo corrijo |

I0 e I1 son habilitadores, no épicas: no tienen historias de usuario y se dividen
directamente en tickets técnicos. I0 es el primer cambio de OpenSpec, que monta el stack
decidido de punta a punta y comprueba lo que los ADR dejaron sin verificar. I1 añade, antes
de E2, una capa pequeña de tests con navegador real (ADR-0021).

## Ids de historias y tickets

Desde el 17/12/2026, las historias se numeran `E<n>-H<m>` (E1-H2) y sus tickets
`E<n>-H<m>.T<k>` (E1-H2.T1). La primera historia, E1-1, y sus tickets, E1-1.1 a E1-1.4,
ya estaban entregados y conservan el formato anterior: E1-1 equivale a E1-H1, y E1-1.3
a E1-H1.T3.

Las épicas de los primeros puestos forman juntas una vertical que ya se puede usar: E1,
E2 y E3 permiten preparar de principio a fin una oferta no urgente y obtener su PDF
firmado; con E5, además, corregirla. E5 va antes que E4 para poder generar y corregir
contratos cuanto antes, aunque todavía no se pueda marcar un encargo como urgente. E6
solo tiene candidatos Should y se puede aplazar entera.

## RNF transversales

Se aplican a todas las épicas:

- **RNF-1** — Tiempo de preparación de una oferta
- **RNF-2** — Uso sin instrucciones
- **RNF-8** — Sin acceso desde internet
- **RNF-9** — Pantalla de ordenador
- **RNF-10** — Idioma y formatos
- **RNF-11** — Puesta en marcha
