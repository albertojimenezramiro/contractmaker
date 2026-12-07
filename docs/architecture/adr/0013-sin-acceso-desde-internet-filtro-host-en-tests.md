# ADR-0013 · Sin acceso desde internet: puerto en `127.0.0.1`, filtro de `Host` y tests que pasan por él

**Fecha:** 07/12/2026 · **Estado:** Aceptado · **Decisión:** D-7 · **Nivel:** Transversal
· **Reemplaza a:** ADR-0007 · **Modifica:** ADR-0002 (versión de Docker y disparador)

## Contexto

Hay que decidir cómo se cumple RNF-8, «Sin acceso desde internet»: 0 intentos de abrir la
herramienta desde fuera de la red local del diseñador que lo consigan, sin exigir que se
impida el acceso desde la misma red local; se mide desde un dispositivo fuera de la red
local, por ejemplo un móvil con datos. Lo que se evita es una web pública; antes de
usarla con clientes reales hay que revisarlo (PA-6).

ADR-0007 decidió publicar el puerto solo en `127.0.0.1` y filtrar la cabecera `Host`. La
revisión adversarial del 07/12/2026 encontró dos defectos (H-11 y H-14 de
[los hallazgos](../hallazgos-decisiones.md)):

- **H-11:** el fixture `User` de NiceGUI, con el que se prueba la interfaz (ADR-0010),
  manda `Host: test`, así que el filtro rechaza con un 400 todos los tests de interfaz.
- **H-14:** ADR-0002 sigue diciendo que exige Docker 28.0.0 o posterior y que el README
  tendrá que indicarlo, aunque ADR-0007 dejó de imponer versión de Docker.

Este ADR repite la decisión de ADR-0007, añade cómo pasan los tests por el filtro y deja
escrito qué cambia en ADR-0002.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-4 — Docker en local, en marcha en 15 minutos o
menos; F-5 — que los tests prueben la configuración real; F-6 — sin acceso desde
internet.
Decisiones previas que limitan: ADR-0001 — imagen Docker local; ADR-0002 — aplicación
web local, con el puerto publicado solo en `127.0.0.1`; ADR-0004 — NiceGUI, que dentro
del contenedor escucha en todas las interfaces; ADR-0010 — la interfaz se prueba con el
fixture `User`.
Condiciones que debe respetar: sin cuentas ni contraseñas; D-10 — la interfaz se prueba
de forma automática; D-11 — que siga abierta.

## Opciones consideradas

### Cómo se impide el acceso desde internet (las de ADR-0007)

- **Solo el puerto en `127.0.0.1`.** A favor: nada que añadir; desde internet no se llega
  al puerto. En contra: queda el camino indirecto de una página maliciosa que use el
  navegador del equipo (*DNS rebinding*).
- **El puerto en `127.0.0.1` y un filtro de `Host`** que solo acepte `127.0.0.1` y
  `localhost`. A favor: cierra ese camino, porque en ese ataque el navegador manda el
  dominio del atacante; unas pocas líneas y un test; no cambia la instalación ni la
  versión de Docker. En contra: un elemento más que mantener al actualizar NiceGUI.
- **El puerto en todas las interfaces, confiando en el router.** En contra: con una IP
  pública o IPv6 global sin filtrar queda en internet, y el firewall del equipo no lo
  evita, porque Docker se lo salta.

### Cómo pasan los tests de interfaz por el filtro (nuevo)

#### A. Que los tests se presenten como `localhost`

El fixture `user` se sustituye en `tests/interfaz/conftest.py` por uno que pide el
original y cambia la dirección de su cliente a `http://localhost`; igual con
`create_user`, si se usa.

- **A favor:** F-5 y F-6, todos los tests de interfaz pasan por el filtro real, y el
  código de producción no sabe nada de los tests; F-1, cinco líneas, comprobadas.
- **En contra:** depende del atributo `User.http_client`, no documentado; si NiceGUI lo
  cambia, los tests de interfaz fallan todos a la vez y con un error claro.

#### B. Lista de nombres admitidos configurable por variable de entorno

- **A favor:** no depende de nada interno de NiceGUI.
- **En contra:** F-6, deja en producción un ajuste con el que se podría abrir el filtro;
  F-5, los tests de interfaz corren con otra configuración.

#### C. Añadir `test` a la lista de producción

- **A favor:** F-1, una palabra.
- **En contra:** el código de producción se doblega a los tests; un nombre de una sola
  palabra puede resolverse en algunas redes locales.

## Decisión

El puerto en `127.0.0.1` y el filtro de `Host`, como en ADR-0007, y los tests de
interfaz se presentan como `localhost` (A). El motivo principal es F-6 al coste mínimo
con F-5: el filtro es lo único que hace falta para que RNF-8 se cumpla sin huecos
conocidos, y los tests prueban exactamente la configuración de producción.

- **Puerto:** el arranque documentado (ADR-0008) lo publica solo en `127.0.0.1`.
- **Filtro:** la aplicación rechaza las peticiones cuya cabecera `Host` no sea
  `127.0.0.1` ni `localhost` (`TrustedHostMiddleware` de Starlette). La lista es fija en
  el código, sin ajuste por configuración.
- **Tests:** `tests/interfaz/conftest.py` sustituye el fixture `user` (y `create_user`,
  si se usa) para que su cliente use `http://localhost`. Un test aparte comprueba que una
  petición con un `Host` ajeno recibe un 400.
- **Sin imponer versión de Docker,** sin filtrar la cabecera `Origin` y sin probar desde
  otro equipo de la red local: RNF-8 acepta el acceso desde la red local, que es lo
  único que expone un Docker anterior a la 28.

**Lo que cambia en ADR-0002.** Su mecanismo sigue valiendo: aplicación web local con el
puerto en `127.0.0.1`. Dejan de valer dos cosas: que exige Docker 28.0.0 o posterior y
que el README tendrá que indicarlo, y su disparador «que otro equipo de la red consiga
abrir la herramienta», que pasa a ser el de RNF-8: que lo consiga un dispositivo fuera
de la red local.

B sería la opción correcta para los tests si NiceGUI quitara `http_client` sin dar otra
forma de fijar el `Host`, con la variable fuera del script de arranque. Publicar solo el
puerto, sin filtro, lo sería si se aceptara por escrito el camino indirecto.

## Consecuencias

- **Buenas:** funciona con el Docker de cualquier distribución; desde internet no se
  llega a la herramienta, ni directamente ni a través del navegador del equipo; todos
  los tests de interfaz pasan por el filtro real; un test vigila que rechace un `Host`
  ajeno.
- **Malas:**
  - con Docker anterior a la 28.0.0, otros equipos de la misma red local pueden abrir la
    herramienta; se acepta, porque RNF-8 no lo exige;
  - cualquier proceso del propio equipo puede llegar al puerto, como ya aceptó ADR-0002;
  - NiceGUI acepta conexiones de socket.io de cualquier origen; sin filtro de `Origin`,
    se acepta mientras los datos sean simulados (PA-6);
  - abrir la herramienta con otro nombre, como la IP de red del equipo, no funciona;
  - los tests de interfaz dependen de `User.http_client`, no documentado.
- **Sobre las decisiones aplazadas:**
  - D-11: queda abierta; no le afecta.
  - D-10 (ADR-0010): no se reemplaza; los tests de interfaz usan el fixture sustituido.
  - D-2 (ADR-0002): queda modificada como dice la decisión.

## Qué haría cambiar la decisión

Que la prueba de RNF-8 desde un dispositivo fuera de la red local consiga abrir la
herramienta; que el test del filtro deje de rechazar un `Host` ajeno; que, al actualizar
NiceGUI, el fixture sustituido deje de funcionar y no haya otra forma pública de fijar el
`Host` (se pasa a B); o que se vaya a usar con clientes reales (PA-6): entonces se revisa
RNF-8 y con él esta decisión.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Publicado en `127.0.0.1`, solo el propio equipo accede al puerto; antes de la 28.0.0, también los equipos del mismo segmento de red | https://docs.docker.com/engine/network/port-publishing/ | 01/12/2026 |
| Un puerto publicado por Docker se salta las reglas de ufw | https://docs.docker.com/engine/network/packet-filtering-firewalls/ | 02/12/2026 |
| NiceGUI 4.1.0 crea su servidor de socket.io con `cors_allowed_origins='*'` | código instalado en la imagen de la prueba de concepto de D-4 | 28/11/2026 |
| `TrustedHostMiddleware` de Starlette 1.10.0 valida `Host` en HTTP y WebSocket; con el filtro, `Host` ajeno da 400 en la página y en socket.io | código y ejecución en la imagen de la prueba de concepto | 01/12/2026 |
| El fixture `User` de NiceGUI 4.1.0 crea su cliente con `base_url='http://test'` y lo guarda en `User.http_client` | `nicegui/testing/user_simulation.py` y `user.py` del paquete 4.1.0 | 07/12/2026 |
| Con el filtro, `user.open("/")` falla con 400; sustituyendo el fixture `user` para usar `http://localhost`, pasa con el filtro igual que en producción | ejecución en `python:3.14-slim` con NiceGUI 4.1.0, Starlette 1.10.0, pytest 9.2.0 y pytest-asyncio 1.5.0 | 07/12/2026 |

- **No comprobado:** si los navegadores actuales bloquean por su cuenta el *DNS
  rebinding* hacia `127.0.0.1`; la prueba de RNF-8 desde un móvil con datos, que se hace
  en la iteración 0.
