## ADDED Requirements

### Requirement: Añadir una orden a un entregable
A un entregable SHALL poder añadírsele cualquier orden del catálogo, sea de la categoría
que sea. Entra sin horas, con un importe de 0,00 €, y se muestra en su sitio según el orden
del catálogo. Para elegirla, las órdenes del catálogo SHALL verse agrupadas en sus
categorías, cada una con su código, su descripción y su tarifa. Una categoría MUST NOT
poder añadirse, y una orden que el entregable ya tiene MUST NOT poder añadirse otra vez;
otro entregable del mismo encargo sí puede tenerla (RF-14).

#### Scenario: A un entregable se le cargan órdenes de otras categorías
- **GIVEN** que una «Perspectiva peatonal interior» del encargo 20260031 tiene 1 h en la 140-100, 0,3 en la 140-102, 0,3 en la 140-103, 0,2 en la 140-104, 0,5 en la 140-105, 0,7 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111, e importa 137,40 €
- **WHEN** el diseñador le añade la 130-100 con 0,1 horas, la 130-102 con 0,2 y la 150-102 con 0,7
- **THEN** esas órdenes muestran 2,20 €, 4,40 € y 15,40 €, y el entregable pasa a 159,40 €

#### Scenario: Una orden añadida entra sin horas, con la descripción y la tarifa del catálogo
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida
- **WHEN** el diseñador le añade la 150-102
- **THEN** el entregable muestra la 150-102 «Modelado mobiliario – Modelado ortogonal», sin horas, a 22,00 €/h y con 0,00 €

#### Scenario: Las órdenes de un entregable van en el orden del catálogo
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con sus órdenes habituales
- **WHEN** el diseñador le añade la 150-102 y, después, la 130-102
- **THEN** el entregable muestra primero la 130-102, después de la 140-100 a la 140-111 y, al final, la 150-102

#### Scenario: Se puede elegir cualquiera de las 29 órdenes del catálogo, agrupadas en sus 7 categorías
- **GIVEN** que la herramienta se ha arrancado sin configuración propia y el encargo 20260031 tiene un entregable
- **WHEN** el diseñador va a añadirle una orden
- **THEN** puede elegir entre las 29 órdenes de la plantilla de presupuesto, agrupadas bajo las categorías 100, 110, 120, 130, 140, 150 y 160, en ese orden, cada una con el código, la descripción y la tarifa de la plantilla

#### Scenario: Una categoría no se puede estimar
- **GIVEN** que el encargo 20260031 tiene un entregable
- **WHEN** el diseñador intenta añadirle la 140 «Imagen estática, render»
- **THEN** no puede elegirla: solo se añaden órdenes

#### Scenario: Una orden no puede estar dos veces en el mismo entregable
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior»; la primera tiene la 140-110 y a la segunda se le ha quitado
- **WHEN** el diseñador intenta añadir la 140-110 a cada una
- **THEN** a la primera no puede añadírsela otra vez, y a la segunda sí

### Requirement: Quitar una orden de un entregable
Cualquier orden de un entregable SHALL poder quitarse con una sola acción, sin pedir
confirmación, y se guarda al momento. Con ella desaparecen sus horas y su importe, y el
importe del entregable baja en lo que importaba. Una orden quitada SHALL poder volver a
añadirse, y vuelve sin horas y en su sitio. Un entregable MAY quedarse sin órdenes: sigue
en el encargo, importa 0,00 € y admite órdenes nuevas (RF-42).

#### Scenario: Al quitar una orden desaparecen sus horas y su importe, sin pedir confirmación
- **GIVEN** que un entregable del encargo 20260031 tiene la 140-109 con 0,2 horas a 22,00 €/h
- **WHEN** el diseñador quita la 140-109
- **THEN** la orden desaparece del entregable sin que se pida confirmación, y el importe del entregable baja 4,40 €

#### Scenario: Una orden quitada se puede volver a añadir, sin horas y en su sitio
- **GIVEN** que al entregable del encargo 20260031 se le ha quitado la 140-109, que tenía 0,2 horas
- **WHEN** el diseñador la vuelve a añadir
- **THEN** aparece entre la 140-108 y la 140-110, sin horas y con 0,00 €

#### Scenario: Un entregable puede quedarse sin órdenes
- **GIVEN** que un entregable del encargo 20260031 tiene órdenes con horas
- **WHEN** el diseñador quita todas sus órdenes
- **THEN** el entregable sigue en el encargo, dice «Este entregable no tiene órdenes de trabajo.» y su importe es 0,00 €
- **AND** se le pueden volver a añadir órdenes

## MODIFIED Requirements

### Requirement: Cada orden conserva en el encargo su descripción y su tarifa
Cuando una orden entra por primera vez en un encargo, al añadir un entregable o al
añadírsela a uno, SHALL tomar la descripción y la tarifa del catálogo en ese momento, y el
encargo MUST conservarlas para todos sus entregables mientras alguno tenga esa orden,
aunque el catálogo cambie. Si ningún entregable del encargo la tiene ya, al volver a entrar
SHALL tomar las del catálogo (RF-39, RF-42).

#### Scenario: Un cambio en el catálogo no cambia una orden ya añadida
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con la 140-100 a 22,00 €/h
- **WHEN** la tarifa de la 140-100 se cambia a 25,00 €/h en el fichero del catálogo y se reinicia la herramienta
- **THEN** la 140-100 de ese entregable sigue a 22,00 €/h, con la descripción que tenía

#### Scenario: Otro entregable del mismo encargo toma la tarifa ya fijada
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con la 140-100 a 22,00 €/h, y que después la tarifa de la 140-100 se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade al encargo otra «Perspectiva peatonal interior»
- **THEN** la 140-100 del entregable nuevo está a 22,00 €/h

#### Scenario: Otro encargo toma la tarifa del catálogo
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con la 140-100 a 22,00 €/h, y que después la tarifa de la 140-100 se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade una «Perspectiva peatonal interior» al encargo 20260032
- **THEN** la 140-100 de ese entregable está a 25,00 €/h

#### Scenario: Lo fijado se olvida cuando ningún entregable tiene ya la orden
- **GIVEN** que el encargo 20260031 tiene una sola «Perspectiva peatonal interior», con la 140-100 a 22,00 €/h, y que después la tarifa de la 140-100 se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador quita ese entregable y añade otra «Perspectiva peatonal interior»
- **THEN** la 140-100 del entregable nuevo está a 25,00 €/h

#### Scenario: Una orden vuelta a añadir toma la tarifa que otro entregable conserva
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», las dos con la 140-109 a 22,00 €/h; que se ha quitado la 140-109 de la primera, y que después su tarifa se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador vuelve a añadir la 140-109 a la primera
- **THEN** la 140-109 de la primera está a 22,00 €/h, porque la segunda la conserva

#### Scenario: Una orden que ya no está en ningún entregable vuelve a entrar con la tarifa del catálogo
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior» con la 140-109 a 22,00 €/h, y que después su tarifa se ha cambiado a 25,00 €/h en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador quita la 140-109 de las dos y la vuelve a añadir a una
- **THEN** la 140-109 de ese entregable está a 25,00 €/h

### Requirement: El lugar de una orden se pone al día con el catálogo
Al contrario que la descripción y la tarifa, el lugar de una orden en el catálogo no queda
fijado: al entrar un entregable con una orden que el encargo ya tiene, o al añadir a un
entregable una orden que el encargo ya tiene, SHALL ponerse al día su lugar en todos los
entregables del encargo que la tienen, sin tocar sus horas. Las órdenes que no entran
conservan el lugar que tenían, así que, después de reordenar el catálogo, un entregable
MAY no seguir el orden actual (RF-39, RF-41).

#### Scenario: Un cambio de lugar en el catálogo se aplica al añadir otro entregable
- **GIVEN** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con 8 horas en la 140-110, y que después la 140-102 se ha puesto antes de la 140-101 en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade al encargo otra «Perspectiva peatonal interior»
- **THEN** el entregable nuevo muestra la 140-100, la 140-102, la 140-101 y después las órdenes de la 140-103 a la 140-111
- **AND** el primero se muestra igual, con sus 8 horas en la 140-110

#### Scenario: Un cambio de lugar en el catálogo se aplica al añadir esa orden a otro entregable
- **GIVEN** que el encargo 20260031 tiene dos «Perspectiva peatonal interior»; la primera tiene la 150-102 con 0,7 horas, y que después la categoría 150 se ha puesto antes de la 140 en el fichero del catálogo y se ha reiniciado la herramienta
- **WHEN** el diseñador añade la 150-102 a la segunda
- **THEN** los dos entregables muestran la 150-102 en el mismo sitio, entre la 140-102 y la 140-103, porque toma el lugar que ahora le da el catálogo y las órdenes de la 140 conservan el suyo
- **AND** la 150-102 del primero conserva sus 0,7 horas
