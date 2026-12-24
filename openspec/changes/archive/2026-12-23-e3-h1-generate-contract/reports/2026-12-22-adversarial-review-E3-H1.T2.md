# Revisión adversarial de E3-H1.T2

- **Fecha:** 22/12/2026.
- **Veredicto:** PASS WITH GAPS. El Major y los dos Minor de tests están corregidos; el otro Minor
  queda escrito como límite.
- **Rango revisado:** `53a2a1b..4cc14e5`.

## Evidencia ejecutada

| Comando | Resultado |
|---|---|
| `./tests.sh` | En verde: 952 tests, Ruff, prueba de humo y comprobaciones de la imagen |
| `./tests-browser.sh` | En verde: 16 tests |
| Mutantes en un worktree temporal | 7 ejecutados: 3 muertos y 4 supervivientes |
| Generación de PDF | Correcta |

## Hallazgos

### AR-1 (Major, confirmado): ningún test distinguía el anticipo del último pago en la plantilla

Intercambiarlos en `template.html` dejaba los tests en verde, porque en el encargo de referencia los
dos valen 224,09 €.

**Corregido** en `0c6bb0d`, con un total impar en céntimos. El mutante muere.

### AR-2 (Minor, confirmado): un carácter que las fuentes no tienen sale en blanco, sin aviso

Con el cliente «建筑设计 🏠 Łódź», en el PDF solo se ve «Łódź» (ADR-0023).

**Aceptado** como límite y escrito en la spec y en el `design.md` en `ffd5278`.

### AR-3 (Minor, confirmado): los tests no veían la lista numerada ni los saltos de página

Cambiar `<ol>` por `<ul>` o quitar `class="new-page"` dejaba los tests en verde, y el texto de la
plantilla cita esos puntos por su número (RF-24).

**Corregido** en `7be224c`. Los tres mutantes mueren.

### AR-4 (Minor, confirmado): ningún test veía la restricción al protocolo `file`

Quitar `allowed_protocols` dejaba los tests en verde: no había una dirección `http` cuya ruta fuera
la de un fichero del paquete (ADR-0023).

**Corregido** en `acb0c03`, con un servidor local que respondería a la petición. El mutante muere.

## Mutantes

| Mutante | Ejecutado | Estado |
|---|---|---|
| Intercambiar `deposit` y `final_payment` en la plantilla | sí | Superviviente (AR-1); muerto tras la corrección |
| `<ol>` → `<ul>` | sí | Superviviente (AR-3); muerto tras la corrección |
| Quitar `class="new-page"` | sí | Superviviente (AR-3); muerto tras la corrección, en cada uno de los dos títulos |
| Quitar `allowed_protocols` | sí | Superviviente (AR-4); muerto tras la corrección |
| Quitar `fail_on_errors` | sí | Muerto |
| Quitar `StrictUndefined` | sí | Muerto |
| `autoescape=False` | sí | Muerto |
| Intercambiar el plazo de realización y el de cambios | no, razonado | Muerto |
| Intercambiar las fechas | no, razonado | Muerto |
| Quitar `break-after: avoid` | no, razonado | Equivalente: es el valor de WeasyPrint |
| Cambiar el `<title>` | no, razonado | Superviviente sin consecuencia |

## Descartados

Ninguno.

## Lo que resistió

- El texto coincide bloque a bloque con el del `.odt`, con el guion de «- Anticipo:» incluido.
- No hay `float` ni redondeos; las fechas y los importes salen de `domain/formats`.
- Los dos controles de maquetación pueden fallar.
- Un usuario arbitrario genera el PDF en la imagen de producción, sin el `.odt` ni `docs/`.
- Solo `contract_pdf` importa Jinja2 y WeasyPrint, con versiones exactas.
- El diff no lleva datos privados, el filtro de `Host` no cambia y el ticket no guarda nada.
