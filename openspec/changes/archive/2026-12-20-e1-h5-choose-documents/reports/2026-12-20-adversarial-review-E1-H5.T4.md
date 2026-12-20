# Revisión adversarial · e1-h5-choose-documents · E1-H5.T4

**Fecha:** 20/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del ticket E1-H5.T4 (grupo 4 de `tasks.md`). El usuario aceptó el hallazgo tal como
está el 20/12/2026.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Confirmado | Con el catálogo reordenado, desmarcar y volver a marcar deja la página en un orden distinto al del encargo hasta que se vuelve a abrir | Aceptado: anotado en `design.md` (decisión 5) |

**Clasificación:** «Confirmado», reproducido con un test de un solo uso. No se descartó
ningún hallazgo.

## Alcance

- Rama `e1/e1-h5-choose-documents`; cambio `openspec/changes/e1-h5-choose-documents`;
  ticket E1-H5.T4 de
  `docs/backlog/E1-crear-encargo/E1-H5-elegir-la-documentacion-del-cliente.md`.
- Rango revisado: `06185a4..54b7ca8`. Los números de línea de este informe son los de
  `54b7ca8`.
- Solo el grupo 4 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `54b7ca8` | Verde: Ruff sin avisos, 519 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| `pytest tests/ui tests/domain` con 6 mutantes en un worktree temporal | Mueren los 6 |
| Búsqueda de emails e IBAN en el diff | Nada sospechoso |
| Reproducción de AR-1 con un test de un solo uso | La página muestra planta y alzado; el encargo guarda alzado y planta |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · La fila no se mueve al volver a marcar con el catálogo reordenado (Minor, confirmado)

`RequiredDocumentList` decide el orden de las filas al dibujarse
(`required_document_list.py:34-41`) y después no las recoloca, para que el teclado no pierda
su sitio. Si el encargo pide la planta (posición 1) y el alzado (posición 2), el catálogo se
reordena y el diseñador desmarca la planta y la vuelve a marcar, el encargo la guarda con la
posición 2, detrás del alzado, y la página la sigue mostrando delante hasta que se vuelve a
abrir. No se pierde ningún dato ni se pide nada de más. Se acepta: solo pasa al reordenar el
catálogo y volver a marcar, y recolocar la fila la movería bajo el puntero.

## Mutantes

Todos sobre `contractmaker/ui/required_document_list.py`.

| Mutante | Ejecutado | Estado |
|---|---|---|
| Quitar la protección contra la llamada repetida al manejador | Sí | Muerto |
| `or` por `and` en la condición que borra las filas | Sí | Muerto |
| No actualizar las casillas al pulsar | Sí | Muerto |
| La posición del catálogo pisa la del encargo | Sí | Muerto |
| Salir sin guardar si el documento ya estaba | Sí | Muerto |
| Primero las posiciones del catálogo en el desempate | Sí | Muerto |
| Quitar el guardado | Razonado | Muerto |
| Invertir la visibilidad del texto de «sin documentación» | Razonado | Muerto |
| No volver a poner `_updating` a falso | Razonado | Muerto |
| Quitar la lista de `JobPage` | Razonado | Muerto |

## Lo que resistió

- Cada scenario de `jobs` que toca el ticket y los tres de dos pestañas de `job-storage`
  tienen su test.
- Marcar lo ya marcado en otra pestaña o desmarcar lo ya desmarcado no duplica ni falla, y
  el aviso de no guardado sale también en esta.
- Un documento que ya no está en el catálogo no puede volver a marcarse.
- Cada pulsación guarda una sola vez.
- El diff no tiene emails, IBAN ni firmas.
