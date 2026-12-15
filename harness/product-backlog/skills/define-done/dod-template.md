```markdown
# Definición de terminado

Actualizado: <fecha>.

Condiciones para dar un ticket por terminado y entregable. No dicen qué hace el ticket
(eso son sus criterios de aceptación), sino cómo se entrega cualquier ticket de su tipo.

El DoD de un ticket = **proyecto + su naturaleza + cada una de sus capas + sus condiciones
propias**. Los tickets citan las condiciones por id.

## Proyecto

- **P-1** <condición comprobable con sí o no> `[CI]`
- **P-2** <…> `[revisión]`

## Naturalezas

Cada ticket declara una.

### Funcionalidad: <qué es>

- **N-FUN-1** <condición> `[revisión]`

### Bug: <qué es>

- **N-BUG-1** <condición> `[revisión]`

<… una sección por naturaleza …>

## Capas

Cada ticket declara una o varias.

### <Capa>: <qué incluye>

- **C-<CAPA>-1** <condición> `[CI]`

<… una sección por capa …>

## Cómo se garantiza

- `[hook]`: un hook de Claude Code bloquea al agente si no se cumple.
- `[CI]`: un paso del pipeline lo comprueba y bloquea la fusión.
- `[revisión]`: lo comprueba la revisión adversarial del PR.
- `[manual]`: lo comprueba una persona antes de cerrar.

Los ids no se reutilizan. Una condición retirada se queda tachada con su fecha:
~~C-<CAPA>-n~~ retirada <fecha>.
```
