"""Pregunta 3 de la POC: maquetación (RNF-4) y tiempo (RNF-5) del PDF."""
import pytest

from app import pdf
from app.demo import encargo_demo

NOTA = ("Incluye mobiliario a medida, iluminación nocturna y dos variantes de acabado "
        "en madera de roble y nogal, según las referencias que aporta el cliente en su "
        "correo, con cielo de atardecer.")[:200]


@pytest.mark.parametrize("n", range(1, 11))
@pytest.mark.parametrize("con_notas", [False, True])
def test_maquetacion_y_tiempo(n, con_notas, tmp_path):
    notas = {i: NOTA for i in range(n)} if con_notas else {}
    r = pdf.generar(encargo_demo(n_entregables=n), tmp_path / f"c{n}.pdf", notas)
    print(f"{n} entregables, notas={con_notas}: {r.paginas} págs, {r.segundos:.2f} s")
    assert r.defectos == []
    assert r.segundos <= 10


def test_el_detector_encuentra_defectos_sin_las_reglas_css(tmp_path, monkeypatch):
    """Control negativo: sin las reglas de salto, el detector debe encontrar algún defecto."""
    original = pdf.html_contrato

    def sin_reglas(encargo, notas=None):
        return (original(encargo, notas)
                .replace("break-inside: avoid;", "").replace("break-after: avoid;", ""))  # noqa

    monkeypatch.setattr(pdf, "html_contrato", sin_reglas)
    defectos = []
    for n in range(1, 11):
        for notas in ({}, {i: NOTA for i in range(n)}):
            defectos += pdf.generar(encargo_demo(n_entregables=n), tmp_path / "x.pdf", notas).defectos
    print("\n".join(sorted(set(defectos))))
    assert defectos
