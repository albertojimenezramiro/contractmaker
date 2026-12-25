# Spec Delta

## ADDED Requirements

### Requirement: Calendario sin fechas en otro formato
El calendario de la fecha de comienzo MUST NOT mostrar ninguna fecha fuera del formato español. No tiene
cabecera con la fecha elegida, que se ve en el campo como «dd/mm/aaaa». Los nombres de los meses y de los
días MUST salir en castellano, con la semana empezando en lunes (RF-43, RNF-10).

#### Scenario: El calendario no pone el mes antes del día
- **GIVEN** un encargo con la fecha de comienzo 25 de diciembre de 2026 y el navegador en inglés
- **WHEN** el diseñador abre el calendario de la fecha de comienzo
- **THEN** no ve «Vie, Dic 25» ni ninguna otra fecha con el mes antes del día
- **AND** el campo muestra «25/12/2026»
