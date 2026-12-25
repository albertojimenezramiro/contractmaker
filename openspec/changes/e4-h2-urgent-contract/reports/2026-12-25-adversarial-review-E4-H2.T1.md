# Revisión adversarial de E4-H2.T1

**Veredicto:** PASS (25/12/2026), con un hallazgo Minor ya resuelto.

## Alcance y evidencia

Rango revisado: `6846f8b..07a4a57`, es decir, lo que la rama añade a `main`. Se toma desde `main`, y no
desde el primer commit del ticket, para no arrastrar el merge que trae E4-H1. Incluye el commit de la
propuesta del cambio (`a02114d`).

Lo ejecutado por el revisor:

- `./tests.sh` sobre `07a4a57`: 1434 en verde, con las pruebas de humo y las comprobaciones de la imagen.
- El contrato no urgente de referencia, compuesto con la plantilla de `6846f8b` y con la actual: el
  mismo HTML.
- Los PDF de un trabajo urgente: leído el texto del de referencia y vistas las páginas 1 a 4 del de 10
  entregables.
- Búsqueda de emails, IBAN e imágenes en las líneas añadidas: ninguno.

No ejecutó `./tests-browser.sh` ni hizo la comprobación a mano con Chrome.

## Hallazgos

### AR-1 · Nada comprobaba el formato de lo nuevo en la plantilla (Minor, confirmado, resuelto)

Los tests comparaban el texto, no las etiquetas. Cambiando a la vez `<h2>- Urgencias -</h2>` por un
`<p>`, quitando `class="amount"` de la celda del recargo y el `<em>` de «urgencias», `./tests.sh`
seguía en verde (1434). El riesgo: un título que deja de ser `h2` puede quedar solo al final de una
página (CA-6) sin que la comprobación de maquetación lo vea. El PDF revisado estaba bien.

**Resolución:** `test_every_title_of_a_clause_is_a_heading`, en
`tests/integration/test_contract_pdf.py`, exige que todo título de cláusula sea `h2`, sea el trabajo
urgente o no. Visto fallar con el título de la cláusula «Urgencias» como `<p>`. La alineación del
importe y la cursiva quedan a la revisión visual.

## Mutantes

| Mutante | Cómo | Estado |
|---|---|---|
| `is_rush` por «recargo mayor que 0» | ejecutado | muerto (`test_a_rush_job_of_no_amount_has_the_rush_conditions`) |
| `self.rush_surcharge() or None` en `job.py` | ejecutado | muerto |
| Sin el `if not is_rush` del párrafo del tiempo para cambios | ejecutado | muerto |
| `h2` por `p`, importe sin `class="amount"` y sin `<em>`, a la vez | ejecutado | sobrevivió (AR-1); el `h2` por `p` ya muere |
| Quitar o mover la cláusula «Urgencias» | razonado | muerto |
| Fila del recargo después del IVA o con otro importe | razonado | muerto |
| Sin el `if not is_rush` de la fila «Plazo de cambios» | razonado | muerto |
| `is_rush` por `revision_days == 0` | razonado | equivalente |

Los muertos ejecutados se corrieron con `test_contract.py` y `test_contract_pdf.py` (`-k rush`); el
superviviente, con la suite completa.

## Descartados

Ninguno.

## Lo que resistió

- Las specs frente al código: cada scenario de urgencia tiene un test de su `THEN`.
- La cláusula «Urgencias» de las condiciones generales, que no se confunde con la de las particulares.
- Los importes: `Decimal`, 370,40 + 185,20 + 116,68 = 672,28 y 336,14 × 2.
- Un dato que falta detiene el contrato; una página atrasada no genera.
- El bloqueo, la durabilidad, los ficheros, la configuración y las fechas, que no se tocan.
- La maquetación con 1 y 10 entregables.
- Las reglas del proyecto, incluida la retirada de la nota de la documentación.
- El contrato no urgente: con la cláusula, fallaría la comparación del texto completo.
