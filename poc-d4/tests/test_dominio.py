"""Pruebas sin interfaz (condición de D-10), con las aceptaciones del PRD."""
from decimal import Decimal as D

from app.domain import Encargo, Entregable, Orden, parse_decimal


def test_importe_orden_rf15():
    assert Orden("x", "", D("0.7"), D("22")).importe == D("15.40")
    assert Orden("x", "", D("0.33"), D("22.50")).importe == D("7.43")  # 7,425


def _encargo_con_subtotal(subtotal: str) -> Encargo:
    return Encargo("1", "c", [Entregable("e", [Orden("x", "", D("1"), D(subtotal))])])


def test_totales_rf17():
    t = _encargo_con_subtotal("370.40").totales()
    assert (t.iva, t.total, t.anticipo, t.ultimo_pago) == (D("77.78"), D("448.18"), D("224.09"), D("224.09"))
    t = _encargo_con_subtotal("102.50").totales()
    assert (t.iva, t.total, t.anticipo, t.ultimo_pago) == (D("21.53"), D("124.03"), D("62.02"), D("62.01"))


def test_plazo_rf18():
    def plazo(horas):
        return Encargo("1", "c", [Entregable("e", [Orden("x", "", D(horas), D("1"))])]).totales().plazo_dias
    assert plazo("33.2") == 5 and plazo("32") == 4


def test_parse_decimal():
    assert parse_decimal("0,2") == D("0.2")
    for malo in ["-1", "abc", "1,234", ""]:
        try:
            parse_decimal(malo)
        except ValueError:
            continue
        raise AssertionError(malo)
