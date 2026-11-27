# POC de D-4: Python 3.14 + NiceGUI 4.1

Prueba de concepto desechable de la decisión D-4 (y del enfoque de D-11). Vive en la rama
`poc/d4-nicegui` y **no se fusiona** con el producto. Límite: 2 días de trabajo.

## Qué responde

1. Con una vista compuesta de dos clases de componente (entregable y fila de orden) y
   10 entregables × 12 órdenes, ¿cada cambio se guarda al salir del campo y los totales
   se ven en 1 segundo o menos (RNF-5, RNF-7)?
2. ¿Esa interacción se prueba de forma automática, sin navegador, con el fixture `User`
   dentro del contenedor?
3. ¿Una plantilla HTML con Jinja2 convertida a PDF (WeasyPrint), con texto de contrato,
   la firma y el presupuesto, sale sin partir el presupuesto ni dejar títulos sueltos en
   10 segundos o menos (RNF-4, RNF-5)?

Si fallan la 1 o la 2, se replantea NiceGUI frente a Streamlit o Flet; si falla la 3, se
mantiene Python y se replantea D-11.

## Estructura

- `app/domain.py`: cálculos de RF-15, RF-17 y RF-18 con `Decimal`; sin dependencias.
- `app/store.py`: guardado detrás de una interfaz; JSON como sustituto (D-5 sigue abierta).
- `app/ui_components.py`: `FilaOrden`, `TarjetaEntregable` y `PanelTotales`.
- `app/vista.py`: `VistaEncargo`, que compone los componentes.
- `app/pdf.py` y `app/templates/`: plantilla Jinja2, firma de ejemplo y detector de
  defectos de maquetación.
- `tests/`: dominio, interfaz (fixture `User`) y PDF.

## Cómo se usa

- `./arrancar.sh`: construye la imagen y arranca en <http://127.0.0.1:8080>. Datos en
  `./datos`, PDF en `./salida`.
- `./tests.sh`: todos los tests dentro del contenedor.
- `./variantes.sh`: los 20 PDF de la condición de RNF-4 en `./salida/variantes`.
