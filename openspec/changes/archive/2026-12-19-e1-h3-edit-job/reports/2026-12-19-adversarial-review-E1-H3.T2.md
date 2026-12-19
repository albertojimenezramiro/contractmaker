# Revisión adversarial · e1-h3-edit-job · E1-H3.T2

**Fecha:** 19/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del ticket E1-H3.T2 (grupo 2 de `tasks.md`). El único hallazgo lo aceptó el
usuario sin cambiar el código y queda apuntado en el backlog de E3.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Dudoso | En un encargo con «PDF generado», un cambio se pierde sin avisar | Aceptado; apuntado en E3 |

**Clasificación:** «Dudoso», la evidencia es real, pero el escenario depende de un estado al
que hoy no se puede llegar, y `design.md` deja esa página para E5. No se descartó ningún
hallazgo.

## Alcance

- Rama `e1/e1-h3-edit-job`; cambio `openspec/changes/e1-h3-edit-job`; ticket E1-H3.T2 de
  `docs/backlog/E1-crear-encargo/E1-H3-completar-los-datos-del-encargo.md`.
- Rango revisado: `05843d9..e27dc96`. Los números de línea de este informe son los de
  `e27dc96`.
- Solo el grupo 2 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `e27dc96` | Verde: Ruff sin avisos, 356 tests, cobertura del 100 %, prueba de humo y comprobación de la imagen |
| 4 mutantes, cada uno con `./tests.sh` en un worktree temporal | Mueren los 4 (ver «Mutantes») |
| Prueba aparte: encargo con «PDF generado», cambiar el cliente y salir del campo | El campo se queda con lo escrito, el disco no cambia, no hay aviso y el registro anota `JobLockedError` |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Un encargo con «PDF generado» parece admitir cambios (Minor, dudoso)

El cliente y el proyecto se pueden editar sea cual sea el estado del encargo
(`contractmaker/ui/job_data_form.py:46`). Al salir del campo, el dominio rechaza el cambio
con `JobLockedError` (línea 58), que nadie captura: el bloqueo de RF-40 aguanta, pero la
pantalla muestra lo escrito como si se hubiera aceptado. Ningún encargo llega hoy a ese
estado. Será posible desde E3, que va antes que E5. El usuario lo aceptó sin cambios el
19/12/2026 y queda como pendiente en `docs/backlog/E3-generar-contrato-pdf/README.md`.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Comparar con el valor del encargo y no con lo que mostraba el campo | `ui/job_data_form.py:55` | Sí | Muerto |
| Reintentar guarda aunque no haya nada pendiente | `ui/job_data_form.py:66` | Sí | Muerto |
| El campo no recibe el valor sin espacios | `ui/job_data_form.py:60` | Sí | Muerto |
| El proceso de CA-9 no llama a `save` | `tests/integration/test_durability.py` | Sí | Muerto |
| Salir de un campo sin cambiarlo no reintenta | `ui/job_data_form.py:56` | No, razonado | Muerto |
| Salir del campo de la fecha no reintenta | `ui/job_data_form.py:44` | No, razonado | Muerto |
| Capturar `Exception` en vez de `JobNotSavedError` | `ui/job_data_form.py:74` | No, razonado | Muerto |
| El aviso no se quita, o se quita también tras un fallo | `ui/job_data_form.py` | No, razonado | Muerto |
| Sin el `logger.warning` | `ui/job_data_form.py` | No, razonado | Muerto |
| Guardar antes de aplicar el cambio al encargo | `ui/job_data_form.py` | No, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Cada scenario de T2 en `jobs` y `job-storage` tiene un test que comprueba su `THEN`, en
  los de datos leyendo el disco, y el código no hace nada que las specs no pidan.
- Dos pestañas: comparten la instancia del encargo, y comparar con lo que mostraba el
  campo impide devolver un dato antiguo.
- Durabilidad: un solo `UPSERT` con `synchronous=EXTRA`; el test de CA-9 falla si no se
  guarda.
- ADR-0018: solo se captura `JobNotSavedError`, y un error de programación sale como
  `ERROR`, sin aviso.
- Capas, tipos, idiomas y citas en los tests.
- Sin cambios en importes, fechas, configuración ni el filtro de `Host`.
- El diff no tiene emails, IBAN ni firmas.
