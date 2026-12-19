# ADR-0018 · Un fallo al guardar llega a la interfaz como un error del dominio

**Fecha:** 19/12/2026 · **Estado:** Aceptado · **Decisión:** D-14 · **Nivel:** Transversal

## Contexto

Viene impuesta por el código existente: se decidió en el diseño de E1-1 (decisión 3)
y se registra aquí porque la seguirá cada operación que guarde, desde E1-H3.

## Decisión

- El repositorio distingue un fallo de escritura (sin permiso, disco lleno, error de
  E/S, base de datos bloqueada o dañada) de un error de programación (un SQL que no
  encaja con el esquema, un mal uso de la conexión).
- Un fallo de escritura se traduce a `JobNotSavedError`, del dominio, sin el detalle
  técnico, que queda encadenado para el registro. Un error de programación sale tal
  cual, para que no se confunda con un problema del entorno.
- La interfaz captura solo `JobNotSavedError`: avisa con un `Notice`, conserva lo
  escrito y lo anota en el registro. Nunca importa la persistencia (ADR-0016).

## Qué haría cambiar la decisión

Que un fallo del entorno salga como error de programación (se vería en el registro), o
que el diseñador necesite distinguir el disco lleno de la falta de permisos para saber
qué hacer (RNF-2).
