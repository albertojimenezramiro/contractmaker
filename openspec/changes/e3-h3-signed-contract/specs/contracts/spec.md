# Spec Delta

## ADDED Requirements

### Requirement: Firma del diseñador en el contrato
El apartado «Conformidad» SHALL mostrar la imagen de la firma del diseñador junto a su nombre, y
MUST NOT mostrarla junto al del cliente. La firma MUST ser la de los datos del diseñador con los que
arrancó la herramienta: la de ejemplo solo sale con los datos de ejemplo (RF-30, RF-33).

#### Scenario: El contrato sale firmado sin configurar nada
- **GIVEN** la herramienta arrancada de la forma documentada, sin configurar nada, y el encargo de referencia
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF muestra la firma de ejemplo en el apartado «Conformidad», junto al nombre del diseñador y no junto al del cliente

#### Scenario: Con datos propios, sale la firma propia
- **GIVEN** que el diseñador ha puesto sus datos y su `firma.png` en su directorio de configuración y ha reiniciado la herramienta
- **WHEN** genera el contrato del encargo de referencia
- **THEN** el PDF muestra su firma, y no la de ejemplo

### Requirement: La firma cabe sin deformarse
La firma SHALL verse entera y con sus proporciones, sea cual sea su tamaño en píxeles hasta el máximo
admitido, 178.956.970. MUST quedar
dentro de los márgenes y MUST NOT tapar ningún texto (RF-30, RNF-4).

#### Scenario: Una firma de cualquier tamaño cabe sin deformarse
- **GIVEN** que la firma del diseñador mide 360 × 120, 4000 × 1000 o 600 × 1200 píxeles
- **WHEN** genera el contrato del encargo de referencia
- **THEN** la firma se ve entera y con sus proporciones, dentro de los márgenes y sin tapar ningún texto

### Requirement: No se genera el contrato sin una firma válida
El contrato MUST NOT generarse si los datos del diseñador no tienen `firma.png`, si no es una imagen PNG
válida y completa, si tiene más de 178.956.970 píxeles, que el PDF no puede incluir, o si está en grises de
16 bits, que no saldría bien en él. El aviso SHALL decir
cuál de las cuatro cosas pasa y que, después de arreglarlo, hay que reiniciar la herramienta. MUST ser el mismo aviso que dice lo que falta en el encargo, con
todo a la vez (RF-30, RF-22).

#### Scenario: Con datos propios sin firma no se genera el contrato
- **GIVEN** el encargo de referencia y un directorio de configuración del diseñador con sus datos y sin `firma.png`
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que falta `firma.png` y que, después de ponerla, hay que reiniciar la herramienta

#### Scenario: Con una firma que no es un PNG válido no se genera el contrato
- **GIVEN** el encargo de referencia y una `firma.png` del diseñador que está vacía, es un JPG con el nombre cambiado o es un PNG cortado a la mitad
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que `firma.png` no es una imagen PNG válida y que, después de cambiarla, hay que reiniciar la herramienta

#### Scenario: Con una firma demasiado grande no se genera el contrato
- **GIVEN** el encargo de referencia y una `firma.png` del diseñador válida de 20000 × 10000 píxeles
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que `firma.png` es demasiado grande y que hay que reducirla y reiniciar la herramienta

#### Scenario: Con una firma en grises de 16 bits no se genera el contrato
- **GIVEN** el encargo de referencia y una `firma.png` del diseñador válida, pero en grises de 16 bits
- **WHEN** el diseñador intenta generar el contrato
- **THEN** no aparece ningún PDF y el encargo sigue «en preparación»
- **AND** el aviso dice que `firma.png` está en grises de 16 bits y que hay que guardarla en 8 bits y reiniciar la herramienta

#### Scenario: Lo que falta en el encargo y lo que falla en la firma se dicen a la vez
- **GIVEN** que falta `firma.png` y que el encargo de referencia no tiene documentación requerida
- **WHEN** el diseñador intenta generar el contrato
- **THEN** el mismo aviso nombra la documentación requerida y `firma.png`

#### Scenario: Completar el encargo no quita el aviso de la firma
- **GIVEN** que el aviso dice que faltan la documentación requerida y `firma.png`
- **WHEN** el diseñador marca un documento
- **THEN** el aviso pasa a decir solo que falta `firma.png`

### Requirement: El apartado «Conformidad» está en una sola página
El título «Conformidad», su texto, la firma y los nombres del cliente y del diseñador MUST estar en la
misma página, con encargos de 1 a 10 entregables y notas de hasta 140 caracteres, caiga donde caiga
el apartado (RNF-4).

#### Scenario: El apartado «Conformidad» no se parte entre dos páginas
- **GIVEN** diez encargos completos, de 1 a 10 entregables, todos con notas de 140 caracteres
- **WHEN** el diseñador genera sus contratos
- **THEN** en cada uno, el título «Conformidad», su texto, la firma y los nombres del cliente y del diseñador están en la misma página

#### Scenario: Tampoco se parte si cae al final de una página
- **GIVEN** un contrato en el que el apartado «Conformidad» no cabe entero en lo que queda de página
- **WHEN** se compone el PDF
- **THEN** el apartado entero, con su título, pasa a la página siguiente

### Requirement: El contrato está listo en 10 segundos o menos
Desde que el diseñador pide generar el contrato hasta que el PDF está en el directorio de salida MUST
pasar 10 segundos o menos, con un encargo de 10 entregables y 12 órdenes en cada uno (RNF-5).

#### Scenario: El contrato de un encargo grande está listo a tiempo
- **GIVEN** un encargo completo con 10 entregables y 12 órdenes con horas en cada uno
- **WHEN** el diseñador genera el contrato
- **THEN** el PDF está en el directorio de salida en 10 segundos o menos
