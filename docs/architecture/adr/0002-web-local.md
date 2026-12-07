# ADR-0002 · Aplicación web local, abierta en el navegador del equipo

**Fecha:** 27/11/2026 · **Estado:** Aceptado; modificado por ADR-0013 (versión de Docker y disparador) · **Decisión:** D-2 · **Nivel:** Fundacional

## Contexto

Hay que decidir si la herramienta se abre en el navegador del equipo del diseñador o en
una ventana propia. El PRD lo deja abierto a propósito: solo exige un ordenador (§2),
acceso solo desde el equipo del diseñador (RNF-8) y una pantalla de 1366 × 768 o mayor
(RNF-9), y al usuario le da igual la forma. Es la primera decisión fundacional pendiente
y condiciona la forma de la arquitectura (D-3) y el lenguaje y framework (D-4).

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-3 — el equipo domina Python y C++ con Qt/QML;
F-4 — Docker en local, en marcha en 15 minutos o menos en un Linux limpio; F-5 — que se
pueda probar bien; F-6 — solo se accede desde el equipo del diseñador; F-7 — datos, PDF y
configuración en directorios del equipo; F-14 — al usuario le da igual la forma.
Decisiones previas que limitan: ADR-0001 — imagen Docker local, sin servicios externos.
Condiciones que debe respetar: D-6 — leer y escribir en directorios montados desde el
equipo; D-7 — limitar el acceso al propio equipo sin cuentas ni contraseñas; D-10 —
probar los cálculos y el contrato sin la interfaz, y la interfaz de forma automática;
D-11 — generar el PDF en local, dentro del contenedor; D-12 — construir y pasar los tests
sin intervención, dentro del contenedor.

Una tercera opción, un programa con ventana propia instalado en el equipo sin Docker, se
descarta de entrada porque choca con ADR-0001.

## Opciones consideradas

### A. Aplicación web local

La herramienta corre en el contenedor y se abre en el navegador del equipo, en una
dirección local, con el puerto publicado solo en `127.0.0.1`.

- **A favor:** F-1 y F-4, arrancar el contenedor y abrir una dirección, sin configurar
  nada en el escritorio del equipo; F-6, publicar en `127.0.0.1` deja el puerto
  accesible solo desde el propio equipo (verificado, con Docker 28.0.0 o posterior);
  F-3, los candidatos en Python que propone el diseñador se usan desde el navegador;
  F-2, si algún día deja de ser local, la forma no cambia.
- **En contra:** F-6, exige Docker 28.0.0 o posterior; en versiones anteriores, equipos
  del mismo segmento de red pueden llegar a los puertos publicados en `127.0.0.1`.
  F-3, deja prácticamente fuera la vía C++ con Qt/QML de escritorio.

### B. Programa con ventana propia, ejecutado dentro del contenedor

La ventana del programa, que corre en el contenedor, aparece en el escritorio del equipo.

- **A favor:** F-3, encaja con la experiencia del diseñador en Qt/QML; F-6, no hay
  puerto de red.
- **En contra:** F-1 y F-4, hay que conectar el contenedor con el servidor gráfico del
  equipo, que es distinto en X11 y en Wayland, sin guía oficial de Docker; los pasos
  dependen del escritorio de cada evaluador y obligarían a una prueba de concepto. F-6,
  el control de acceso de X11 es por máquina o por conexiones locales, así que abrirlo
  al contenedor lo abre a cualquier proceso local (deducción a partir de la
  documentación de xhost). Además, el equipo de cada evaluador necesitaría las librerías
  gráficas adecuadas, con riesgo de errores de enlazado por diferencias con el entorno
  de desarrollo.

## Decisión

A, aplicación web local. El motivo principal son F-1 y F-4: todo lo que exige la
restricción de Docker está verificado en esta opción, mientras que B obliga a resolver,
sin guía oficial, la conexión gráfica entre el contenedor y el escritorio de cada
evaluador, un trabajo que no aporta nada al producto. El diseñador también la prefiere
por eso: sin ventana propia no hay que levantar ventanas, ni instalar librerías gráficas
en otros equipos, ni pelear con el enlazado dinámico.

## Consecuencias

- **Buenas:** arranque sin configuración gráfica en el equipo; nada de librerías
  gráficas ni errores de enlazado en los equipos de los evaluadores; el acceso se limita
  al propio equipo publicando el puerto en `127.0.0.1`; la interfaz se puede probar de
  forma automática con un navegador sin pantalla.
- **Malas:** exige Docker 28.0.0 o posterior, que el README tendrá que indicar; la vía
  C++ con Qt/QML de escritorio queda prácticamente fuera de D-4 (no se ha comprobado si
  Qt tiene una forma viable de servirse al navegador); hay un puerto local abierto
  mientras la herramienta está arrancada, accesible para cualquier proceso del propio
  equipo, lo que se acepta porque el usuario es único (§2).
- **Sobre las decisiones aplazadas:** D-6, D-10, D-11 y D-12 quedan abiertas. D-7 queda
  abierta con una precisión en su condición: publicar solo en `127.0.0.1`, con Docker
  28.0.0 o posterior. En D-4 siguen dentro los candidatos de navegador.

## Qué haría cambiar la decisión

Que se retire la restricción de Docker de la sección 9 del PRD y PA-1, de modo que se
pueda instalar en el equipo sin contenedor; o que la prueba de RNF-8 falle con el puerto
publicado en `127.0.0.1`, es decir, que otro equipo de la red consiga abrir la
herramienta.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Por defecto, Docker publica los puertos en todas las interfaces; publicados en `127.0.0.1`, solo el propio equipo puede acceder | https://docs.docker.com/engine/network/port-publishing/ | 27/11/2026 |
| En versiones anteriores a la 28.0.0, equipos del mismo segmento de red pueden llegar a puertos publicados en `127.0.0.1` | https://docs.docker.com/engine/network/port-publishing/ | 27/11/2026 |
| Qt usa en Linux el plugin xcb (X11) por defecto, y Wayland como alternativa elegible con `QT_QPA_PLATFORM` | https://doc.qt.io/qt-6/linux-requirements.html, https://doc.qt.io/qt-6/qpa.html | 27/11/2026 |
| El control de acceso de xhost es por máquina o por conexiones locales, suficiente solo para un puesto de un solo usuario | https://xorg.freedesktop.org/archive/X11R7.7/doc/man/man1/xhost.1.xhtml | 27/11/2026 |

- **No comprobado:** si la documentación oficial de Docker describe alguna forma
  admitida de mostrar en el escritorio del equipo la ventana de un programa del
  contenedor (solo se revisó su portada); si Qt tiene una forma viable de servirse al
  navegador.
