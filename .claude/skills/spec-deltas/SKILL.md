---
name: spec-deltas
description: Presenta en la conversación qué cambian las specs delta de un cambio de OpenSpec respecto a las specs consolidadas, requisito a requisito y scenario a scenario, con las líneas que salen en rojo, las que entran en verde y las palabras cambiadas marcadas. Úsala cuando el usuario quiera revisar las specs de un cambio (después de /openspec-propose o de /openspec-update-change, y antes de archivar), o cuando pida ver las diferencias de las specs de un cambio.
argument-hint: "[nombre del cambio de OpenSpec]"
---

# Diferencias de las specs de un cambio

En un requisito MODIFIED, el delta copia el requisito entero, así que leerlo no dice qué
cambia. Esta skill lo presenta: qué scenarios no cambian, cuáles entran, cuáles salen y
qué palabras cambian en los demás.

Los hechos los da `spec_deltas.py`, que lee el cambio y las specs consolidadas con la CLI
de OpenSpec (`openspec show --json`) y compara sin interpretar. Tu trabajo es elegir el
cambio, ejecutar el script y presentar su salida tal cual. No compares tú los ficheros: el
riesgo que evita esta skill es que se escape un cambio de una palabra.

Argumento: $ARGUMENTS

## Pasos

1. **Cambio.** El del argumento. Si no hay, el que se deduzca de la conversación o, si hay
   uno solo, el de `openspec list --json`. Si hay varios y no está claro, pregunta.
2. **Ejecuta el script** desde la raíz del repositorio:
   ```bash
   python3 .claude/skills/spec-deltas/spec_deltas.py <cambio>
   ```
   Añade `--store <id>` si el cambio vive en un store de OpenSpec. Si el script falla,
   enseña el error y para.
3. **Presenta la salida tal cual**, sin resumirla, reordenarla ni reescribirla: copia el
   Markdown entero en tu respuesta, también los `>` de las citas. Los colores solo existen
   dentro de los bloques `diff`, así que no los cambies por otro formato.
4. **Después, y solo si hace falta, añade notas breves:**
   - un scenario marcado `RENAMED (probable)` que, al leerlo, no sea el mismo con otro
     nombre: dilo, porque el emparejamiento es una heurística de parecido;
   - un `⚠`, o un requisito con «Sin cambios reales»: explica qué significa (un delta que
     no encuentra su requisito, o uno que lo copia sin cambiarlo y solo añade ruido).

   No añadas un resumen de los cambios ni tu opinión sobre ellos salvo que el usuario la
   pida.

## Qué muestra

- Una línea por capability con cambios, con su nombre y el enlace a su delta. Una
  capability nueva lleva `ADDED` y nada más: se lee en su fichero.
- Por cada requisito con cambios de una capability modificada, su título con la etiqueta
  de OpenSpec y el enlace a su línea:
  - `ADDED`: la descripción y todos sus scenarios, enteros y en verde, para no tener que
    abrir el fichero.
  - `REMOVED`: el requisito entero de la spec consolidada, en rojo, porque no está en
    ningún fichero del cambio.
  - `RENAMED`: «antiguo» → «nuevo»; si además cambia, también `MODIFIED`.
  - `MODIFIED`: la descripción, solo si cambia, entera y frase a frase (las líneas cortadas
    a mano no cuentan como cambio); después, sus scenarios con cambios y, al final, la
    lista de los que no cambian.
- Los scenarios van en una cita (`>`) debajo de su requisito, para que se vea de quién
  cuelgan. Cada scenario con cambios: `ADDED` entero en verde; `REMOVED` entero en rojo
  (en OpenSpec, un scenario que el MODIFIED no copia desaparece sin avisar); `MODIFIED`
  entero, con los pasos sin cambios en color normal; `RENAMED (probable)` si se parece lo
  bastante a uno que sale.
- En una línea que cambia, las palabras distintas van entre `⟦` y `⟧`, en la roja y en la
  verde.

## Límites

- No valida el cambio: para eso está `openspec validate --strict`.
- Muestra lo que las specs dicen, no si deben decirlo.
