# Revisión adversarial · E3-H3.T2

**Fecha:** 24/12/2026 · **Veredicto:** PASS WITH GAPS

Subagente `code-reviewer`, sin el contexto de la implementación, sobre `c07c741..e33e25f`.

## Evidencia ejecutada

- `./tests.sh` sobre `e33e25f`: 1270 tests, 99 % de cobertura, prueba de humo y comprobaciones de la imagen
  de producción, en verde.
- 16 firmas PNG poco habituales por `is_complete_png` y `ContractPdfRenderer`, y una generación de punta a
  punta con una de 20000 × 10000.
- 6 mutantes, contra 67 tests de contrato (firma, «Conformidad», contrato completo y márgenes), no contra
  `./tests.sh` entero.

## Hallazgos

Los dos, confirmados al reproducirlos, y corregidos.

### AR-4 · Una firma de más de 178.956.970 píxeles dejaba el contrato sin firma y sin aviso (Major)

La comprobación propia la aceptaba, Pillow se negaba a abrirla y WeasyPrint componía el PDF sin ella, sin
error: el encargo quedaba bloqueado con un contrato sin firmar. Con 13000 × 13000 sí salía.

**Resolución** (`85e0779`, aprobada por el usuario): es un cuarto problema de firma. Se avisa al arrancar y no
se genera el contrato. Las specs, el diseño (decisiones 1 a 3) y la tarea 2.4 lo recogen.

### AR-5 · Ningún test comprobaba que la firma se pinta entera (Minor)

`Page.anchors` da la caja de la imagen, que no cambia si un contenedor la recorta: con
`overflow: hidden; width: 4cm` en `.signing`, los tests seguían en verde con la firma cortada por la mitad.

**Resolución** (`2198049`): los tests de CA-6 comprueban que ninguna caja que rodea la firma recorta, con su
control. El mutante, repetido, hace fallar los seis casos.

## Mutantes

| Mutante | Dónde | Estado |
|---|---|---|
| Quitar `break-inside: avoid` de `.conformity` | `contract.css` | Muerto: 3 tests, los de la franja |
| Poner la firma en la celda del cliente | `template.html` | Muerto: 2 tests |
| Quitar `max-height: 2.5cm` | `contract.css` | Muerto: 2 tests (600 × 1200) |
| Hueco de 1 cm con `overflow: hidden` | `contract.css` | Muerto: 24 tests |
| Entregar una imagen vacía cuando no hay firma | `contract_pdf/__init__.py` | Muerto: 3 tests |
| `.signing` con `overflow: hidden; width: 4cm` | `contract.css` | Superviviente; muerto tras AR-5 |
| Quitar solo el `raise` y seguir hacia `super().fetch` | `contract_pdf/__init__.py` | No ejecutado; equivalente |
| Quitar `max-width` o cambiar `bottom: 0` por `top: 0` | `contract.css` | No ejecutado; muerto según las medidas |

## Lo que resistió

CA-1 y CA-2, desde la integración y desde la página; CA-6, con las medidas exactas y un cliente de 100 letras;
CA-7, con la franja y su control; firmas entrelazadas, en grises de 1 bit, en color de 16 bits, muy
alargadas, con bloques de texto grandes, con un perfil ICC dañado o con orientación EXIF; la dirección de la
firma, que no abre ningún protocolo; las reglas del proyecto y la privacidad del diff. CA-8 es de T3 y no se
juzgó.

Las correcciones de AR-4 y AR-5 no han pasado una segunda revisión adversarial.
