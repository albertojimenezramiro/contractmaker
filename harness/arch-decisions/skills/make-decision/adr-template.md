# Plantilla de ADR

Dos variantes: la completa, para las decisiones que se evalúan, y la corta, para las que
impone una restricción.

## Variante completa

```markdown
# ADR-<NNNN> · <Decisión tomada, en pocas palabras>

**Fecha:** <fecha> · **Estado:** Aceptado · **Decisión:** D-<n> · **Nivel:** <Fundacional, Transversal o Acotada>
**Reemplaza a:** <ADR-<NNNN>, o quitar la línea>

## Contexto

<Qué hay que decidir y por qué ahora.>

Factores que pesan, por prioridad: <F-n — factor; F-m — factor>.
Decisiones previas que limitan: <ADR-n — qué limita, o «ninguna»>.
Condiciones que debe respetar: <D-n — condición, o «ninguna»>.

## Opciones consideradas

### <Opción A> <versión verificada>

- **A favor:** <frente a qué factor, F-n>
- **En contra:** <frente a qué factor, F-n>

### <Opción B> <versión verificada>

…

## Decisión

<La opción elegida y el motivo principal, ligado a los factores de más prioridad.>

## Consecuencias

- **Buenas:** <…>
- **Malas:** <…; incluidas las que se aceptan a sabiendas>
- **Sobre las decisiones aplazadas:** <D-n: deja abierta / cierra la condición «…»>

## Qué haría cambiar la decisión

<Disparador observable; si se puede, ligado a un umbral de un RNF o a una restricción.>

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| <versión estable de la opción A> | <URL oficial> | <fecha> |
| <capacidad decisiva> | <URL oficial> | <fecha> |

- **No comprobado:** <lo que no se pudo confirmar, o «nada»>
- **POC:** <pregunta, límite de tiempo y resultado, o quitar la línea>
```

## Variante «decisión impuesta»

```markdown
# ADR-<NNNN> · <Decisión, en pocas palabras>

**Fecha:** <fecha> · **Estado:** Aceptado · **Decisión:** D-<n> · **Nivel:** <nivel>

## Contexto

Viene impuesta por <la restricción, citando su origen: restricción del PRD, organización
o código existente>.

## Decisión

<Lo que se usa.>

## Qué haría cambiar la decisión

<Que la restricción deje de aplicar, y cómo se sabría.>
```

## Reemplazo

En un ADR reemplazado solo cambia el estado:

```markdown
**Estado:** Reemplazado por ADR-<NNNN>
```
