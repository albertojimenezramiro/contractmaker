# ADR-0007 · Sin acceso desde internet: puerto en `127.0.0.1` y filtro de `Host`

**Fecha:** 02/12/2026 · **Estado:** Reemplazado por ADR-0013 · **Decisión:** D-7 · **Nivel:** Transversal

## Contexto

Hay que decidir cómo se cumple RNF-8, «Sin acceso desde internet», revisado el
02/12/2026 (H-40 del PRD): 0 intentos de abrir la herramienta desde fuera de la red
local del diseñador que lo consigan, sin exigir que se impida el acceso desde la misma
red local; se mide desde un dispositivo fuera de la red local, por ejemplo un móvil con
datos. Lo que se evita es una web pública; antes de usarla con clientes reales hay que
revisarlo (PA-6).

La versión anterior de RNF-8 exigía que nadie pudiera abrirla desde otro equipo de la
misma red. Eso obligaba a imponer Docker 28.0.0 o posterior y a filtrar las peticiones
en la aplicación (H-2 de [los hallazgos](../hallazgos-decisiones.md)). El diseñador lo
relajó porque lo que quería evitar era una web pública.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-4 — Docker en local, en marcha en 15 minutos o
menos; F-6 — sin acceso desde internet.
Decisiones previas que limitan: ADR-0001 — imagen Docker local; ADR-0002 — aplicación
web local, con el puerto publicado solo en `127.0.0.1`; ADR-0004 — NiceGUI, que dentro
del contenedor escucha en todas las interfaces.
Condiciones que debe respetar: sin cuentas ni contraseñas; D-6, D-10 y D-12 — que sigan
abiertas.

## Opciones consideradas

### A. Publicar el puerto solo en `127.0.0.1`, y nada más

- **A favor:** F-1 y F-4, nada que añadir; F-6, desde internet no se llega al puerto, ni
  siquiera con Docker anterior a la 28, que solo lo expone al mismo segmento de red
  local.
- **En contra:** F-6, queda un camino indirecto: una página maliciosa abierta en el
  navegador del equipo mientras la herramienta está arrancada podría hacer que el propio
  navegador hable con ella (*DNS rebinding*) y sacar los datos a internet.

### B. A, más un filtro de la cabecera `Host` en la aplicación

La aplicación solo responde a peticiones dirigidas a `127.0.0.1` o `localhost`.

- **A favor:** F-6, cierra el camino indirecto de A, porque en ese ataque el navegador
  manda en `Host` el dominio del atacante; F-1, unas pocas líneas y un test; F-4, no
  cambia cómo se instala ni se arranca, ni qué versión de Docker hace falta.
- **En contra:** F-1, un elemento más que mantener al actualizar NiceGUI.

### C. Publicar el puerto en todas las interfaces y confiar en el router

- **A favor:** F-1, ni siquiera hay que indicar `127.0.0.1`.
- **En contra:** F-6, depende de cada red: con una IP pública o IPv6 global sin
  filtrar en el router, la herramienta queda en internet, y el firewall del equipo no
  lo evita, porque un puerto publicado por Docker se lo salta.

## Decisión

B: el arranque documentado publica el puerto solo en `127.0.0.1`, como fija ADR-0002, y
la aplicación rechaza las peticiones cuya cabecera `Host` no sea `127.0.0.1` ni
`localhost`. El motivo principal es F-6 al coste mínimo: el filtro es lo único que hace
falta para que RNF-8 se cumpla sin huecos conocidos, y no cambia nada para quien instala
o usa la herramienta.

No se impone versión de Docker, no se filtra la cabecera `Origin` y no se prueba desde
otro equipo de la red local: el RNF-8 revisado acepta el acceso desde la red local, que
es lo único que expone un Docker anterior a la 28.

A sería la opción correcta si se quisiera el mínimo absoluto y se aceptara por escrito
el camino indirecto, improbable y con datos simulados en el MVP. C no lo es en ningún
caso con el RNF-8 actual.

## Consecuencias

- **Buenas:** funciona con el Docker de cualquier distribución, sin pasos de
  instalación añadidos; desde internet no se llega a la herramienta, ni directamente ni
  a través del navegador del equipo; un test automático vigila el filtro.
- **Malas:**
  - con Docker anterior a la 28.0.0, otros equipos de la misma red local pueden abrir la
    herramienta; se acepta, porque RNF-8 no lo exige;
  - cualquier proceso del propio equipo puede llegar al puerto, como ya aceptó ADR-0002;
  - NiceGUI acepta conexiones de socket.io de cualquier origen; sin filtro de `Origin`,
    se acepta mientras los datos sean simulados (PA-6);
  - abrir la herramienta con otro nombre, como la IP de red del equipo, no funciona.
- **Sobre las decisiones aplazadas:**
  - D-6: queda abierta; su arranque documentado publica el puerto solo en `127.0.0.1`.
  - D-10: queda abierta, con un test más: una petición con un `Host` ajeno se rechaza.
  - D-12: queda abierta; ese test corre sin intervención, dentro del contenedor.
- **Sobre ADR-0002:** su mecanismo sigue valiendo y no se reemplaza. La prueba de RNF-8
  que cita su disparador, «que otro equipo de la red consiga abrir la herramienta», pasa
  a ser la del RNF-8 revisado: que un dispositivo fuera de la red local consiga abrirla.

## Qué haría cambiar la decisión

Que la prueba de RNF-8 desde un dispositivo fuera de la red local consiga abrir la
herramienta; que el test del filtro deje de rechazar un `Host` ajeno, por ejemplo al
actualizar NiceGUI; o que se vaya a usar con clientes reales (PA-6): entonces se revisa
RNF-8 y con él esta decisión, por ejemplo para añadir el filtro de `Origin` o impedir
también el acceso desde la red local.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Publicado en `127.0.0.1`, solo el propio equipo accede al puerto; antes de la 28.0.0, también los equipos del mismo segmento de red | https://docs.docker.com/engine/network/port-publishing/ | 01/12/2026 |
| Un puerto publicado por Docker se salta las reglas de ufw | https://docs.docker.com/engine/network/packet-filtering-firewalls/ | 02/12/2026 |
| Docker 29.10.1 es la última versión (24/11/2026) | https://docs.docker.com/engine/release-notes/ | 01/12/2026 |
| NiceGUI 4.1.0 crea su servidor de socket.io con `cors_allowed_origins='*'` | código instalado en la imagen de la prueba de concepto de D-4 (`nicegui/nicegui.py`) | 28/11/2026 |
| `TrustedHostMiddleware` de Starlette 1.10.0 valida `Host` en peticiones HTTP y WebSocket | código instalado en la imagen (`starlette/middleware/trustedhost.py`) | 01/12/2026 |
| Con el filtro en una aplicación NiceGUI 4.1.0: `Host` `127.0.0.1` o `localhost`, 200 en la página y en socket.io; `Host` ajeno, 400 en los dos | ejecución en la imagen de la prueba de concepto | 01/12/2026 |

- **No comprobado:** si los navegadores actuales bloquean por su cuenta el *DNS
  rebinding* hacia `127.0.0.1`; la prueba de RNF-8 desde un móvil con datos, que se hace
  en la iteración 0.
