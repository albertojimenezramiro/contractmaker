# ADR-0011 · Integración continua con GitHub Actions y el mismo script que en local

**Fecha:** 07/12/2026 · **Estado:** Aceptado; modificado por ADR-0021 (un segundo script y un segundo trabajo) · **Decisión:** D-12 · **Nivel:** Transversal

## Contexto

Hay que decidir qué se ejecuta en cada cambio y dónde. El proyecto se evalúa por su
código, sus tests y su documentación, y la revisión del máster se hace sobre el
repositorio. El repositorio irá a GitHub, público; hoy aún no tiene remoto.

La integración continua no forma parte de la herramienta: la restricción de no usar
servicios externos (F-4) se refiere a ejecutarla, no a desarrollarla.

Factores que pesan, por prioridad: F-1 — una persona, MVP medido antes de marzo de 2027;
F-2 — semilla de un producto real; F-5 — se evalúan el código y los tests, así que tiene
que verse que pasan en cada cambio; F-15 — sin coste de operación.
Decisiones previas que limitan: ADR-0001 — imagen Docker construida desde el
repositorio; ADR-0010 — tests en tres niveles con pytest, sin navegador, dentro del
contenedor; el lint y la cobertura se deciden aquí.
Condiciones que debe respetar: D-12 — que la construcción y los tests se ejecuten sin
intervención, dentro del contenedor; D-9 y D-11 — que sigan abiertas.

## Opciones consideradas

En las tres se ejecuta lo mismo, con un solo script: construir la imagen de test, el
lint con Ruff y los tests con un informe de cobertura. Se diferencian en dónde.

### A. GitHub Actions, en cada push y en cada pull request

Un workflow que hace checkout y ejecuta el script.

- **A favor:** F-5, cada cambio deja un resultado visible en GitHub, con historial, que
  quien evalúa ve sin ejecutar nada; F-1, un fichero de unas 15 líneas, porque el trabajo
  está en el script; F-15, gratis en repositorios públicos; se puede exigir que pase
  antes de fusionar en `main`.
- **En contra:** depende del remoto en GitHub; cada ejecución construye la imagen desde
  cero.

### B. Un hook local de git (`pre-push`) que ejecuta el script

- **A favor:** F-1, sin remoto ni cuenta.
- **En contra:** F-5, no deja rastro que se pueda evaluar; se puede saltar; cada push
  espera a la construcción y a los tests; depende de cómo esté configurado cada clon.

### C. A, más un hook `pre-commit` local solo con Ruff

- **A favor:** el lint se detecta en segundos, antes del commit.
- **En contra:** F-1, otra pieza que configurar en cada clon, que aporta poco a una sola
  persona que ya ejecuta el script.

## Decisión

A: GitHub Actions en cada push y en cada pull request, ejecutando el mismo script que en
local. El motivo principal es F-5 con F-1: la integración continua solo vale para la
evaluación si deja constancia, y con el script compartido su mantenimiento es casi nulo.

Lo que se ejecuta:

- **Imagen de test.** El Dockerfile tiene dos etapas: la de producción y una de test que
  añade pytest, pytest-asyncio, pytest-cov y Ruff. La imagen que usa el diseñador no
  lleva las herramientas de desarrollo.
- **Lint**, dentro del contenedor: `ruff check` y `ruff format --check`. Las reglas por
  defecto más el orden de los imports, los fallos frecuentes y la sintaxis moderna
  (`I`, `B`, `UP`); el detalle se ajusta en la iteración 0. La versión de Ruff se fija en
  las dependencias de test y se sube a mano.
- **Tests**, dentro del contenedor: los tres niveles de ADR-0010, con un informe de
  cobertura sin umbral.
- **Un solo script** (`tests.sh`) hace los tres pasos, igual en el equipo y en la
  integración continua.

En `main` solo se fusiona con la integración continua en verde; se configura en GitHub
cuando exista el remoto.

B sería la opción correcta si el proyecto se entregara sin GitHub, como red local y no
como integración continua de verdad. C, si el lint fallara a menudo en la integración
continua.

## Consecuencias

- **Buenas:** cada cambio queda probado y a la vista en GitHub; lo que pasa en el equipo
  pasa igual en la integración continua; la imagen de producción no lleva herramientas
  de desarrollo; sin coste.
- **Malas:**
  - hasta que exista el remoto, la integración continua no funciona y solo queda el
    script local;
  - cada ejecución construye la imagen desde cero;
  - el informe de cobertura sin umbral no impide que baje.
- **Sobre las decisiones aplazadas:**
  - D-9: queda abierta; no le afecta.
  - D-11: queda abierta; su comprobación automática del PDF entra en el mismo script.

## Qué haría cambiar la decisión

Que el repositorio no se aloje en GitHub (se pasa al servicio equivalente, con el mismo
script); que una ejecución supere los 10 minutos (se cachean las capas de la imagen); o
que el repositorio pase a privado y agote la cuota incluida.

## Verificación

| Qué se comprobó | Fuente | Fecha |
|---|---|---|
| Los ejecutores estándar de GitHub Actions son gratis en repositorios públicos; GitHub Free incluye 12 $ al mes de cómputo en privados | https://docs.github.com/en/billing/managing-billing-for-your-products/managing-billing-for-github-actions/about-billing-for-github-actions | 07/12/2026 |
| `ubuntu-latest` es Ubuntu 26.04 y trae Docker 29.4.2 | https://github.com/actions/runner-images | 07/12/2026 |
| `actions/checkout` va por la v7 | https://github.com/actions/checkout | 07/12/2026 |
| Ruff 0.17.6 (19/11/2026); pytest-cov 7.1.0 (21/03/2026) | https://pypi.org/project/ruff/, https://pypi.org/project/pytest-cov/ | 07/12/2026 |
| `pre-push` puede impedir el push; `pre-commit` se salta con `--no-verify` | https://git-scm.com/docs/githooks | 07/12/2026 |

- **No comprobado:** cuánto tarda en GitHub construir la imagen con WeasyPrint; se ve en
  la primera ejecución, en la iteración 0.
