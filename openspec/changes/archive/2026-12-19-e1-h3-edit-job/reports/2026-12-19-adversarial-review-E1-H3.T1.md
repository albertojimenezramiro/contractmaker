# Revisión adversarial · e1-h3-edit-job · E1-H3.T1

**Fecha:** 19/12/2026 · **Veredicto:** PASS (0 Blocker, 0 Major, 1 Minor)

Revisión del ticket E1-H3.T1 (grupo 1 de `tasks.md`). El único hallazgo lo aceptó el
usuario sin cambios.

| Id | Gravedad | Clasificación | Qué pasa | Estado |
|---|---|---|---|---|
| AR-1 | Minor | Dudoso | `/encargo/` y `/encargo/2026/0031` dan el 404 de NiceGUI, en inglés | Aceptado sin cambios |

**Clasificación:** «Dudoso», la evidencia es real, pero el escenario depende de algo que no
está escrito en el cambio, el PRD ni un ADR. No se descartó ningún hallazgo.

## Alcance

- Rama `e1/e1-h3-edit-job`; cambio `openspec/changes/e1-h3-edit-job`; ticket E1-H3.T1 de
  `docs/backlog/E1-crear-encargo/E1-H3-completar-los-datos-del-encargo.md`.
- Rango revisado: `e69389c..9b119bc`. Los números de línea de este informe son los de
  `9b119bc`.
- Solo el grupo 1 de `tasks.md`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` en `9b119bc` | Verde: Ruff sin avisos, 343 tests, cobertura del 100 % y prueba de humo |
| `pytest` con 4 mutantes en un worktree temporal | Mueren los 4 (ver «Mutantes») |
| Peticiones a las rutas | `/encargo/` y `/encargo/2026/0031` dan 404; `/encargo/abc` da 200; `/foo` da 404 |
| `git worktree list` al terminar | El worktree temporal está borrado |

## Hallazgos

### AR-1 · Una dirección de encargo mal escrita puede dar un 404 en inglés (Minor, dudoso)

La ruta `/encargo/{number}` (`contractmaker/app.py:30`) solo admite un segmento no vacío.
Con `/encargo/` o `/encargo/2026/0031` no se ve «No existe el encargo …», sino la página
404 de NiceGUI. Las specs piden el caso de un número (`20269999`, `abc`), y una dirección
cualquiera como `/foo` ya se comportaba igual. Solo se llega escribiendo mal la dirección a
mano y no se pierde ningún dato. El usuario lo aceptó sin cambios el 19/12/2026.

## Mutantes

| Mutante | Dónde | Ejecutado | Estado |
|---|---|---|---|
| Sin la comprobación `str(contract_number) != number` | `ui/job_page.py:22` | Sí | Muerto |
| `PageHeader("ContractMaker", back=True)` en el inicio | `ui/home_page.py:22` | Sí | Muerto |
| Sin ocultar el aviso de «no guardado» al crear | `ui/new_job_form.py:58` | Sí | Muerto |
| La página muestra siempre «en preparación» | `ui/job_page.py:45` | Sí | Muerto |
| Sin `except KeyError` o `except ValueError` | `ui/job_page.py` | No, razonado | Muerto |
| `back=False` en la página de un encargo que no existe | `ui/job_page.py` | No, razonado | Muerto |
| Un campo sin `readonly` | `ui/job_data_form.py` | No, razonado | Muerto |
| `str(date)` en vez de `format_date`, o cliente y proyecto cambiados | `ui/job_data_form.py` | No, razonado | Muerto |
| Sin `@click.stop`, otro `href` u otros `args` de `rowClick` | `ui/job_list.py` | No, razonado | Muerto (compara el texto) |
| Otro `js_handler` en «← Encargos» | `ui/base.py` | No, razonado | Muerto (compara el texto) |
| La tabla o el aviso de lista vacía se ven cuando no toca | `ui/job_list.py` | No, razonado | Muerto |
| `LINK_CSS` cambiado o sin añadir | `ui/theme.py` | No, razonado | Muerto |

## Descartados

Ninguno.

## Lo que resistió

- Los scenarios de «Abrir un encargo desde la lista» y los de «Crear un encargo» y la lista
  que el cambio modifica coinciden con el código. Abrir con el teclado y con Ctrl se
  comprueba solo a mano (tarea 1.5).
- Números raros en la dirección, el contrato de `KeyError` del repositorio y el filtro de
  `Host` en la ruta nueva.
- La página es de solo lectura, así que no esquiva el bloqueo del encargo.
- Sin cambios en dinero, persistencia, fechas ni ficheros.
- La navegación después de crear.
- Reglas del proyecto: capas, tipos, citas en los tests, idiomas, guía de interfaz y
  catálogo.
- El diff no tiene emails, IBAN ni firmas.
