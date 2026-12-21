# E2-H2 - Ajustar las órdenes de un entregable

**Épica**: E2 - Estimar el precio y el plazo de cada entregable \
**Job**: JTBD-3 \
**RF**: RF-14, RF-42

## Historia

**Como** diseñador que estima un entregable cuyo trabajo no coincide con sus órdenes habituales, \
**quiero** quitar las órdenes que no se necesitan y añadir cualquier otra del catálogo, sea de la categoría que sea, \
**para** que el precio cubra el trabajo real, también el que no es un entregable, como la maqueta.

## Criterios de aceptación

**CA-1 — A un entregable se le cargan órdenes de otras categorías** \
**DADO** que una «Perspectiva peatonal interior» del encargo 20260031 tiene las horas de la «Perspectiva frontal desde la puerta 4K» del contrato 20240024 (1 h en la 140-100, 0,3 en la 140-102, 0,3 en la 140-103, 0,2 en la 140-104, 0,5 en la 140-105, 0,7 en la 140-108, 0,2 en la 140-109, 8 en la 140-110 y 0,5 en la 140-111) e importa 137,40 € \
**CUANDO** el diseñador le añade la 130-100 con 0,1 horas, la 130-102 con 0,2 y la 150-102 con 0,7 \
**ENTONCES** esas órdenes muestran 2,20 €, 4,40 € y 15,40 €, y el entregable pasa a 159,40 €

**CA-2 — Una orden añadida entra sin horas, con la descripción y la tarifa del catálogo** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» recién añadida \
**CUANDO** el diseñador le añade la 150-102 \
**ENTONCES** el entregable muestra la 150-102 «Modelado mobiliario – Modelado ortogonal», sin horas, a 22,00 €/h y con 0,00 €

**CA-3 — Las órdenes de un entregable van en el orden del catálogo** \
**DADO** que el encargo 20260031 tiene una «Perspectiva peatonal interior» con sus órdenes habituales \
**CUANDO** el diseñador le añade la 150-102 y, después, la 130-102 \
**ENTONCES** el entregable muestra primero la 130-102, después de la 140-100 a la 140-111 y, al final, la 150-102

**CA-4 — Se puede elegir cualquiera de las 29 órdenes del catálogo, agrupadas en sus 7 categorías** \
**DADO** que la herramienta se arranca por primera vez, sin configurar nada \
**CUANDO** el diseñador va a añadir una orden a un entregable del encargo 20260031 \
**ENTONCES** puede elegir entre las 29 órdenes de la plantilla de presupuesto, agrupadas en las categorías 100, 110, 120, 130, 140, 150 y 160, cada una con el código, la descripción y la tarifa de la plantilla

**CA-5 — Una categoría no se puede estimar** \
**DADO** que el encargo 20260031 tiene un entregable \
**CUANDO** el diseñador intenta añadirle la 140 «Imagen estática, render» \
**ENTONCES** no puede: solo se añaden órdenes

**CA-6 — Una orden no puede estar dos veces en el mismo entregable** \
**DADO** que el encargo 20260031 tiene dos «Perspectiva peatonal interior»; la primera tiene la 140-110 y a la segunda se le ha quitado \
**CUANDO** el diseñador intenta añadir la 140-110 a cada una \
**ENTONCES** a la primera no puede añadírsela otra vez, y a la segunda sí

**CA-7 — Al quitar una orden desaparecen sus horas y su importe, sin pedir confirmación** \
**DADO** que un entregable del encargo 20260031 tiene la 140-109 con 0,2 horas a 22 €/h \
**CUANDO** el diseñador quita la 140-109 \
**ENTONCES** la orden desaparece del entregable sin que se pida confirmación, y el importe del entregable baja 4,40 €

**CA-8 — Una orden quitada se puede volver a añadir, sin horas y en su sitio** \
**DADO** que al entregable del encargo 20260031 se le ha quitado la 140-109, que tenía 0,2 horas \
**CUANDO** el diseñador la vuelve a añadir \
**ENTONCES** aparece entre la 140-108 y la 140-110, sin horas y con 0,00 €

**CA-9 — Un entregable puede quedarse sin órdenes** \
**DADO** que un entregable del encargo 20260031 tiene órdenes con horas \
**CUANDO** el diseñador quita todas sus órdenes \
**ENTONCES** el entregable sigue en el encargo, sin órdenes, con un importe de 0,00 € y sin horas \
**Y** se le pueden volver a añadir órdenes

**CA-10 — Las órdenes añadidas y quitadas se conservan aunque la herramienta se cierre de golpe** \
**DADO** que el diseñador ha añadido la 130-102 con 0,2 horas a un entregable del encargo 20260031, le ha quitado la 140-109 y ha pasado a otro dato \
**CUANDO** la herramienta se cierra a la fuerza y el diseñador la vuelve a abrir \
**ENTONCES** el entregable tiene la 130-102 con 0,2 horas y no tiene la 140-109

**CA-11 — Una orden que ya no está en ningún entregable vuelve a entrar con la tarifa del catálogo** \
**DADO** que el encargo 20260031 tiene dos «Perspectiva peatonal interior», las dos con la 140-109 a 22,00 €/h \
**CUANDO** el diseñador quita la 140-109 de la primera, la tarifa de la 140-109 se cambia a 25,00 €/h en el fichero del catálogo, se reinicia la herramienta y el diseñador vuelve a añadir la 140-109 a la primera \
**ENTONCES** la 140-109 de la primera entra a 22,00 €/h, porque la segunda la conserva \
**Y** si después la quita de las dos y la vuelve a añadir a una, entra a 25,00 €/h
