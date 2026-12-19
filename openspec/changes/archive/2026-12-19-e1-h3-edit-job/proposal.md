# Proposal

## Why

Un encargo se crea con lo que se sabe en ese momento, pero después no hay forma de
abrirlo, completarlo ni corregirlo. La historia E1-H3
(`docs/backlog/E1-crear-encargo/E1-H3-completar-los-datos-del-encargo.md`) pide abrirlo
desde la lista y cambiar su cliente, su proyecto y su fecha de comienzo sin botón de
guardar y sin perder nada (RF-7 en parte, RF-1, RF-43, RNF-7). La página que abre es
también donde E1-H4 y E1-H5 pondrán los entregables y la documentación.

## What Changes

Agrupado por ticket, en su orden de implementación:

- **E1-H3.T1 · La página del encargo, que se abre desde la lista.** Cada encargo tiene su
  página, `/encargo/{número}`, con su número, su estado, su cliente, su proyecto y su
  fecha de comienzo, todavía sin poder cambiarlos, y «← Encargos» para volver. Se abre
  pulsando su fila, o su número, que es un enlace. Un número que no existe lo dice. Al
  crear un encargo se abre su página, en lugar de la notificación «Encargo 20260025
  creado», que desaparece. Estrena la pieza base `PageHeader`.
- **E1-H3.T2 · El cliente y el proyecto se cambian en la página y se guardan al salir del
  campo.** Solo se guarda lo que el diseñador ha cambiado en ese campo, así que dos
  pestañas no se pisan. Si no se puede guardar, un aviso lo dice y se queda hasta que un
  guardado vaya bien.
- **E1-H3.T3 · La fecha de comienzo se cambia en la página.** Se guarda al salir del
  campo o al elegir un día en el calendario. Una fecha que no existe muestra su error y
  no se guarda.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `jobs`: se añaden abrir un encargo, cambiar sus datos, cambiar su fecha de comienzo y
  el aviso de un cambio no guardado; al crear un encargo se abre su página, lo que cambia
  los scenarios que suponían seguir en la lista.
- `job-storage`: el cierre forzado también cubre un cambio en un encargo que ya existía
  (CA-9), y dos pestañas con el mismo encargo no se pisan aunque una muestre un dato
  antiguo (CA-11).

## Impact

- **Código nuevo:** `contractmaker/ui/job_page.py`, `contractmaker/ui/job_data_form.py` y
  la pieza `PageHeader` en `contractmaker/ui/base.py`.
- **Código modificado:** `contractmaker/app.py` (la ruta), `contractmaker/ui/job_list.py`,
  `contractmaker/ui/new_job_form.py`, `contractmaker/ui/home_page.py`, `DateField` en
  `contractmaker/ui/base.py` y `dev/component_catalog.py`.
- **Tests existentes:** cambian los que, después de crear un encargo, miran la lista, la
  notificación o el formulario sin volver a abrir la página.
- **Datos:** sin cambios en el esquema. El dominio y la persistencia no cambian.
- **Documentación:** `docs/interfaz.md`: las cuatro reglas de guardado y la retirada de
  la notificación de creación, aprobadas por el usuario el 19/12/2026, y los componentes
  nuevos en la tabla de los que ya existen.
- **Sin dependencias nuevas.**
- **Fuera de este cambio:** los entregables y la documentación en la página (E1-H4,
  E1-H5); la página de un encargo con «PDF generado», en solo lectura y con «Poner en
  preparación» (E5); repintar las demás pestañas cuando cambia un dato (ADR-0016).
