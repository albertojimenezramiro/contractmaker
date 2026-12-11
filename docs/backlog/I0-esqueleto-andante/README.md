# I0 · Esqueleto andante (habilitador)

**Habilitador técnico:** no es una épica ni aporta funcionalidad al diseñador. No tiene
historias de usuario: se divide directamente en tickets técnicos, que pasan a OpenSpec
como los de las épicas. Se implementa con los primeros cambios de OpenSpec.

**Resultado:** la herramienta arranca con el script de arranque, guarda y lista algo de
verdad, y los tests, el lint y la integración continua pasan. Las decisiones de
arquitectura que no se pudieron comprobar sobre el papel quedan comprobadas antes de
empezar E1.
**Depende de:** ninguna
**Terminada cuando:** está construido lo de «Qué se construye» y se cumplen todas las
comprobaciones de «Qué se comprueba». Si una comprobación falla, se aplica el disparador
del ADR que la pide antes de empezar E1.

## Qué se construye

| Pieza | ADR |
|---|---|
| `Dockerfile` en dos etapas (producción y test); script de arranque con los directorios, `--user`, el puerto en `127.0.0.1` y `TZ=Europe/Madrid` | ADR-0001, ADR-0011, ADR-0015 |
| Aplicación NiceGUI con interfaz, dominio y persistencia separados, y el filtro de `Host` | ADR-0003, ADR-0004, ADR-0013 |
| Carga y validación de la configuración TOML de ejemplo, con respaldo por bloques | ADR-0009 |
| Repositorio SQLite con el esquema versión 1, migraciones numeradas con copia previa, instancia única de cada encargo y repositorio en memoria para los tests | ADR-0016 |
| Módulo de cálculo con `Decimal` y la trampa `FloatOperation` | ADR-0012 |
| Una pantalla mínima que guarda y lista algo de verdad | ADR-0004, ADR-0016 |
| Tests en tres niveles, Ruff, `tests.sh` y el workflow de GitHub Actions | ADR-0010, ADR-0011 |

## Qué se comprueba

| Comprobación | ADR | RNF |
|---|---|---|
| Un cierre forzado (`SIGKILL`) no pierde ningún cambio confirmado | ADR-0016, ADR-0010 | RNF-7 |
| Dos pestañas con el mismo encargo no se pisan | ADR-0016 | RNF-7 |
| El dominio rechaza cambios en un encargo con «PDF generado» | ADR-0016 | — |
| Una migración se aplica con su copia previa | ADR-0016 | — |
| La lista de 500 encargos tarda 2 s o menos de extremo a extremo, midiendo dónde se va el tiempo | ADR-0016, ADR-0012 | RNF-6 |
| Desde un móvil con datos no se puede abrir la herramienta | ADR-0013 | RNF-8 |
| Los tests de interfaz pasan por el filtro de `Host` real, y un `Host` ajeno recibe 400 | ADR-0013 | RNF-8 |
| NiceGUI funciona con un usuario sin permisos sobre el directorio de la aplicación, y la base de datos queda del usuario del equipo | ADR-0015 | — |
| La fecha del contrato calculada de madrugada (00:30, hora de Madrid) es la de España | ADR-0015 | — |
| El script avisa si el directorio de datos está en una carpeta de red (por ejemplo, una montada desde el gestor de archivos) y arranca igualmente | ADR-0015 | RNF-7 |
| Los mensajes de validación de la configuración y el respaldo por bloques | ADR-0009 | — |
| Con un navegador en inglés se escriben «0,2» y «dd/mm/aaaa», y el calendario sale en castellano | ADR-0010 | RNF-10 |
| La integración continua pasa en GitHub, y cuánto tarda la construcción | ADR-0011 | — |

Las comprobaciones manuales (el móvil, el navegador en inglés y el tiempo de la lista)
se anotan en la hoja de mediciones (ADR-0010).

Cómo se genera el PDF lo decide D-11, todavía pendiente, así que I0 no genera PDF. La
comprobación de que un PDF generado de madrugada lleva la fecha de España y queda del
usuario del equipo pasa a E3.

## Tickets

| Ticket | Depende de |
|---|---|
| [I0-T1 · Estructura, Docker, arranque e integración continua](tickets/I0-T1-estructura-docker-arranque-ci.md) | — |
| [I0-T2 · Configuración, persistencia, cálculo y pantalla mínima](tickets/I0-T2-configuracion-persistencia-calculo-pantalla.md) | I0-T1 |
| [I0-T3 · Comprobaciones manuales y mediciones](tickets/I0-T3-comprobaciones-manuales-mediciones.md) | I0-T2 |

Cada ticket es un fichero con su estado, su origen, el cambio de OpenSpec que lo
implementa y sus criterios de terminado.

| Origen | Elementos |
|---|---|
| Hallazgos | H-13 de `docs/architecture/hallazgos-decisiones.md` |
| ADR | ADR-0009, ADR-0010, ADR-0011, ADR-0012, ADR-0013, ADR-0016, ADR-0015 |
| RNF | RNF-6, RNF-7, RNF-8, RNF-10 |
