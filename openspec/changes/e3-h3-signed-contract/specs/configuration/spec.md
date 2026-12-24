# Spec Delta

## ADDED Requirements

### Requirement: Firma propia que no se puede usar
Al arrancar, la `firma.png` que acompaña a los datos del diseñador SHALL comprobarse entera, no solo
su principio. Si no es una imagen PNG válida y completa, si tiene más de 178.956.970 píxeles o si está en
grises de 16 bits, la herramienta
MUST arrancar igualmente, sin usar la firma de ejemplo, y MUST avisar en castellano de qué fichero es,
qué le pasa y que no se podrá generar el PDF hasta cambiarlo y reiniciar (RF-30, RF-33, RNF-10).

#### Scenario: Firma que no es un PNG válido
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` que está vacía, es un JPG con el nombre cambiado o es un PNG cortado a la mitad
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, y avisa de que esa `firma.png` no es una imagen PNG válida y de que no se podrá generar el PDF hasta cambiarla y reiniciar la herramienta

#### Scenario: Firma demasiado grande
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` válida de 20000 × 10000 píxeles
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, y avisa de que esa `firma.png` es demasiado grande y de que no se podrá generar el PDF hasta reducirla y reiniciar la herramienta

#### Scenario: Firma en grises de 16 bits
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` válida en grises de 16 bits
- **WHEN** arranca la herramienta
- **THEN** arranca con los datos propios, y avisa de que esa `firma.png` está en grises de 16 bits y de que no se podrá generar el PDF hasta guardarla en 8 bits y reiniciar la herramienta

#### Scenario: Firma válida de cualquier tamaño
- **GIVEN** un directorio propio con `disenador.toml` y una `firma.png` válida de 360 × 120, 4000 × 1000 o 600 × 1200 píxeles
- **WHEN** arranca la herramienta
- **THEN** arranca con esa firma y sin ningún aviso sobre ella
