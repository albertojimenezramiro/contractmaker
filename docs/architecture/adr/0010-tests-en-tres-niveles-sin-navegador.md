# ADR-0010 · Tests en tres niveles con pytest, sin navegador

**Fecha:** 07/12/2026 · **Estado:** Aceptado; modificado por ADR-0021 (la opción B, un nivel con navegador real) · **Decisión:** D-10 · **Nivel:** Transversal

## Contexto

Hay que decidir qué se prueba, a qué nivel y cómo se automatiza. El proyecto se evalúa
por su código, sus tests y su documentación, y lo desarrolla una sola persona con un
plazo fijo.

Lo que pide el PRD: RNF-3, 0 diferencias en céntimos y en días con los contratos de
referencia; RNF-7, 0 cambios confirmados perdidos al forzar el cierre; RNF-4, 0 defectos
de maquetación del PDF, medidos con revisión visual; RNF-10, interfaz y contrato en
castellano y con formatos españoles; RF-14 y RF-16, horas y tarifas con hasta 2
decimales; RF-1 y RF-27, una fecha de comienzo que se escribe. Varios RNF se miden por
definición con cronómetro, revisión visual o una persona distinta del diseñador (RNF-1,
RNF-2, RNF-4, RNF-5, RNF-6, RNF-8, RNF-9, RNF-10, RNF-11).

La revisión adversarial del 28/11/2026 (H-8 de [los hallazgos](../hallazgos-decisiones.md))
señaló que ninguna decisión atendía los formatos españoles al escribir datos: si los
campos siguen el idioma del navegador, en uno en inglés no se acepta la coma o la fecha
se ve como «11/28/2026».

La prueba de concepto de D-4 (rama `poc/d4-nicegui`) fijó un estilo que el equipo
aprobó: pytest dentro del contenedor y la interfaz probada con el fixture `User` de
NiceGUI, sin navegador.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-16 — dominio, persistencia e interfaz separados;
F-5 — se evalúan el código y los tests; F-8 — exacto al céntimo; F-9 — maquetación del
PDF; F-10 — no perder nada confirmado; F-13 — castellano, con formatos españoles.
Decisiones previas que limitan: ADR-0003 — un proceso con capas; ADR-0004 — Python 3.14
con NiceGUI; ADR-0006 — repositorio con implementación SQLite y de memoria; ADR-0007 —
un test del filtro de `Host`; ADR-0009 — la carga de la configuración se prueba sin la
aplicación.
Condiciones que debe respetar: D-10 — los cálculos y el contrato se prueban sin la
interfaz, la carga de la configuración sin arrancar la aplicación, y la interfaz de
forma automática; D-12 — que la construcción y los tests corran sin intervención, dentro
del contenedor; D-9 y D-11 — que sigan abiertas.

## Opciones consideradas

Las tres comparten una base: pytest con pytest-asyncio, tests de dominio, de integración
y de interfaz con `User`, todo dentro del contenedor, y las mediciones manuales que pide
el PRD. Se diferencian en lo que añaden.

### A. La base, sin navegador, con una regla de diseño para los formatos

Ningún campo depende del idioma del navegador; los tests de `User` cubren cómo se
interpreta lo escrito.

- **A favor:** F-1, nada más que instalar y tests rápidos; F-5, tres niveles claros en
  el repositorio; D-12, corre en el contenedor tal cual.
- **En contra:** F-13 y F-9, lo que solo se ve en un navegador real (el aspecto con su
  idioma, el desplazamiento horizontal de RNF-9, los errores de JavaScript) queda en
  manual: `User` simula el JavaScript y no tiene desplazamiento.

### B. La base, más una capa pequeña con navegador real

El fixture `Screen` de NiceGUI (Selenium con Chrome sin ventana), para unos pocos tests:
un navegador en inglés con números y fechas, el recorrido a 1366 × 768 sin
desplazamiento horizontal y ningún error de JavaScript.

- **A favor:** F-13 y RNF-9 vigilados de forma automática; F-5, la pirámide completa.
- **En contra:** F-1, Chrome en una imagen de test aparte y más pesada, con tests lentos
  y más frágiles; la documentación de NiceGUI recomienda `Screen` solo si es
  absolutamente necesario; D-12, la integración continua tiene que construir esa imagen.

### C. La base, con los criterios de aceptación en Gherkin

Con pytest-bdd, los criterios de aceptación de cada RF como escenarios en ficheros
`.feature`, con pasos en Python.

- **A favor:** F-5, la traza del PRD a los tests se lee sin abrir el código.
- **En contra:** F-1, una capa de pasos que mantener; duplica los escenarios de las
  especificaciones de OpenSpec; los tests de interfaz con `User` encajan peor en pasos
  genéricos.

## Decisión

A: tests en tres niveles con pytest, sin navegador. El motivo principal es F-1 sin
perder F-5: los tres niveles cubren todo lo que se puede automatizar con sentido a esta
escala, y corren rápido dentro del contenedor.

**Herramientas.** pytest y pytest-asyncio en modo `auto`, con el plugin
`nicegui.testing.user_plugin`. Un `tests.sh` construye la imagen y pasa los tests dentro
del contenedor.

**Niveles:**

- `tests/domain`: sin entrada ni salida. Los cálculos (RF-15 a RF-22), con RNF-3
  probado contra los contratos de referencia 20240024 y 20230023 (totales, IVA, pagos y
  plazos, al céntimo y al día); el bloqueo de RF-40; las copias del catálogo de RF-39;
  las condiciones para generar el PDF (RF-23).
- `tests/integration`: con ficheros en un directorio temporal. Los mismos tests contra
  el repositorio de SQLite y el de memoria (ADR-0006); la migración con copia previa; la
  durabilidad, con un proceso hijo que guarda y se mata con `SIGKILL` (RNF-7); la carga
  de la configuración (ADR-0009); la generación del PDF con la comprobación automática de
  maquetación que decida D-11; el filtro de `Host` (ADR-0007).
- `tests/ui`: con el fixture `User`, componentes y vistas, incluido cómo se
  interpretan los números y las fechas escritos.

**Formatos al escribir datos (H-8).** Regla de diseño: ningún campo depende del idioma
del navegador. Los números (horas, tarifas) se escriben en campos de texto que la
aplicación interpreta a la española, con coma decimal; la fecha se escribe como texto
`dd/mm/aaaa`, y el calendario, si lo hay, va en castellano. En la iteración 0 se
comprueba una vez a mano con un navegador en inglés.

**Traza.** Cada test cita en su nombre o en su docstring el RF o el RNF que prueba.

**Mediciones manuales.** RNF-1, RNF-2, la revisión visual de RNF-4, RNF-5, RNF-6, RNF-8,
RNF-9, RNF-10 y RNF-11 se miden como dice el PRD y se anotan en una hoja de mediciones
en `docs/`, con la fecha y el resultado de cada una, que se crea con la primera
medición. No se sustituyen por tests.

B sería la opción correcta si la interfaz acaba teniendo bastante comportamiento propio
del navegador y aparecen regresiones de maquetación o de formato que solo se descubren al
medir. C lo sería si la traza legible del PRD a los tests pesara más que su
mantenimiento, por ejemplo sin especificaciones de OpenSpec.

## Consecuencias

- **Buenas:** una sola orden pasa todos los tests, dentro del contenedor y sin
  navegador; cada capa se prueba por separado; los contratos de referencia vigilan RNF-3
  en cada cambio; los formatos al escribir datos no dependen del navegador del usuario.
- **Malas:**
  - el desplazamiento horizontal a 1366 × 768, el aspecto en un navegador real y los
    errores de JavaScript solo se descubren al medir a mano;
  - los campos numéricos y de fecha son propios, no los nativos del navegador, y su
    interpretación hay que escribirla y probarla;
  - la traza se mantiene a mano: nada impide un test sin RF citado.
- **Sobre las decisiones aplazadas:**
  - D-12: queda abierta; su condición se cumple con un solo comando dentro del
    contenedor, sin navegador. El lint y la cobertura se deciden allí.
  - D-11: queda abierta; su comprobación automática de maquetación entra en
    `tests/integration`.
  - D-9: queda abierta; los tests de RNF-3 valen para cualquier representación exacta.

## Qué haría cambiar la decisión

Que una medición manual de RNF-9 o RNF-10 encuentre un defecto que ningún test
automático detectó, o que la comprobación con un navegador en inglés falle: entonces se
añade la capa B, solo para ese caso.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| NiceGUI 4.1.0 (24/11/2026) es la última versión | https://pypi.org/project/nicegui/ | 07/12/2026 |
| El plugin se activa con `-p nicegui.testing.user_plugin` y pide pytest-asyncio en modo `auto` | https://nicegui.io/documentation/section_testing | 07/12/2026 |
| `User` no necesita Selenium ni navegador; simula el JavaScript y no tiene desplazamiento | https://nicegui.io/documentation/user | 07/12/2026 |
| `Screen` arranca un navegador real con Selenium, solo probado con Chrome, y se recomienda solo si es absolutamente necesario | https://nicegui.io/documentation/screen | 07/12/2026 |
| pytest 9.2.0 (27/10/2026); selenium 4.54.0 (23/11/2026); pytest-bdd 9.0.1 (31/10/2026, fecha de un resumen de la página) | https://pypi.org/ | 07/12/2026 |
| QDate de Quasar tiene la propiedad `locale` con los nombres de meses y días | https://quasar.dev/vue-components/date | 07/12/2026 |
| Con `User`, sin navegador, se probaron recalcular, guardar al salir del campo, rechazar horas no válidas y generar el PDF; «0,2» se interpretó con un análisis propio | prueba de concepto, rama `poc/d4-nicegui` | 27/11/2026 |

- **No comprobado:** que NiceGUI pase la propiedad `locale` a `ui.date` con `.props()`
  (su documentación no lo menciona); el tamaño de una imagen con Chrome. Lo primero se
  comprueba en la iteración 0, junto con la prueba en un navegador en inglés y la de
  durabilidad con `SIGKILL`.
