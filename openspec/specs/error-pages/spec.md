# error-pages Specification

## Purpose

Que el diseñador entienda en castellano qué ha pasado cuando una dirección no existe o una página no se
puede mostrar, y pueda volver a sus encargos (RNF-10).

## Requirements

### Requirement: Dirección que no existe
Una dirección que no corresponde a ninguna pantalla MUST mostrar «Esta página no existe.» y el enlace
«← Encargos», y MUST responder con el código 404. MUST NOT mostrar textos en inglés, códigos ni nombres de
excepciones (RNF-10).

#### Scenario: Una dirección que no existe lo dice en castellano
- **WHEN** el diseñador abre `/encargo`, sin número, o `/noexiste`
- **THEN** ve «Esta página no existe.» y el enlace «← Encargos»
- **AND** no ve ningún texto en inglés, ni «404», ni el nombre de una excepción

#### Scenario: Desde esa página se vuelve a los encargos
- **GIVEN** que el diseñador está en la página de una dirección que no existe
- **WHEN** pulsa «← Encargos»
- **THEN** ve la lista de encargos

### Requirement: Página que no se puede mostrar
Si una página falla al pintarse, el diseñador MUST ver «No se ha podido mostrar la página», que puede
volver a intentarlo, que el detalle está en el terminal y el enlace «← Encargos». El detalle técnico MUST
ir solo al registro (RNF-7, RNF-10).

#### Scenario: Un fallo al pintar una página se avisa en castellano
- **GIVEN** que leer los encargos guardados falla
- **WHEN** el diseñador abre la lista de encargos
- **THEN** ve «No se ha podido mostrar la página», qué puede hacer y el enlace «← Encargos»
- **AND** no ve ningún texto en inglés ni el texto del error, que queda en el registro
