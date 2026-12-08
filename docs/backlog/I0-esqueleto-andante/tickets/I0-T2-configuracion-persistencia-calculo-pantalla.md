# I0-T2 · Configuración, persistencia, cálculo y pantalla mínima

**Estado:** pendiente
**Origen:** [I0 · Esqueleto andante](../README.md)
**Depende de:** I0-T1
**Cambio de OpenSpec:** —

## Qué

La carga de la configuración TOML, el módulo de cálculo y el repositorio SQLite, con
una pantalla mínima que crea un encargo y lo muestra en la lista. Cada pieza con sus
tests en el nivel que le toca.

## Terminado cuando

- [ ] La configuración de ejemplo carga; un fichero con errores da su mensaje con el
  fichero y la línea; y funciona el respaldo por bloques (ADR-0009).
- [ ] El módulo de cálculo usa `Decimal` y la trampa `FloatOperation` está activa
  (ADR-0012).
- [ ] El esquema versión 1 se crea con migraciones numeradas, y una migración se aplica
  con su copia previa (ADR-0014).
- [ ] Un cierre forzado con `SIGKILL` no pierde ningún cambio confirmado (ADR-0014,
  RNF-7).
- [ ] Dos pestañas con el mismo encargo no se pisan (ADR-0014, RNF-7).
- [ ] El dominio rechaza cambios en un encargo con «PDF generado» (ADR-0014).
- [ ] La base de datos queda del usuario del equipo (ADR-0015).
- [ ] La fecha del contrato calculada a las 00:30, hora de Madrid, es la de España
  (ADR-0015).
