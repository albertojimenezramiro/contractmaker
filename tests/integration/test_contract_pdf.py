"""The contract in PDF: its text, its layout and what the image needs to make it."""

import itertools
import os
import re
import struct
import subprocess
import sys
import threading
import zipfile
from collections.abc import Iterator
from dataclasses import fields, replace
from datetime import date
from decimal import Decimal
from html import unescape
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest
from jinja2 import UndefinedError
from weasyprint import Document
from weasyprint.urls import FatalURLFetchingError

from contractmaker.configuration.loader import load_configuration
from contractmaker.contract_pdf import ContractPdfRenderer
from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract import Contract, ContractDeliverable, QuoteLine, QuoteSummary
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer, SignatureProblem
from contractmaker.domain.job import Job
from tests.png_files import png
from tests.reference_jobs import ELEVATION_PLAN, FLOOR_PLAN, WORK_ORDERS, job_of_no_amount, reference_job

ROOT = Path(__file__).resolve().parents[2]
ODT = ROOT / "docs" / "flujo actual" / "plantillas" / "Contrato renderización arquitectónica.odt"
ODF_TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"

# What the template has written where the data of the designer go.
ODT_NAME, ODT_EMAIL, ODT_IBAN = "Alberto Jiménez Ramiro", "3dmagister@gmail.com", "XXX-XXXX-XX"
DESIGNER = Designer("Berta Ejemplo", "berta@example.org", "ES00 0000 0000 0000 0000 0000", png())

# The user of the computer is not one of the image (ADR-0015).
ARBITRARY_ID = 54321

# Uncompressed, so that the names of the embedded fonts can be read in the file.
MINIMAL_PDF = """
import sys
from weasyprint import HTML

serif, sans = "font-family: 'Liberation Serif'", "font-family: 'Liberation Sans'"
html = f'<h1 style="{sans}">Condiciones</h1><p style="{serif}">Contrato</p>'
sys.stdout.buffer.write(HTML(string=html).write_pdf(uncompressed_pdf=True))
"""


def test_an_arbitrary_user_composes_a_pdf_with_the_liberation_fonts() -> None:
    """ADR-0023: the image has the libraries and the fonts of the contract, for the user of any computer."""
    as_root = os.getuid() == 0
    result = subprocess.run(
        [sys.executable, "-c", MINIMAL_PDF],
        user=ARBITRARY_ID if as_root else None,
        group=ARBITRARY_ID if as_root else None,
        extra_groups=[] if as_root else None,
        env={"HOME": "/tmp"},
        capture_output=True,
        timeout=60,
        check=False,
    )

    assert result.returncode == 0, result.stderr.decode()
    assert result.stdout.startswith(b"%PDF-")
    assert b"Liberation-Serif" in result.stdout
    assert b"Liberation-Sans" in result.stdout


def _normalized(text: str) -> str:
    return " ".join(text.split())


def _odt_text(element: ElementTree.Element) -> str:
    """The text of a paragraph of an ODT, where runs of spaces, tabs and line breaks are elements."""
    text = element.text or ""
    for child in element:
        if child.tag == f"{ODF_TEXT}s":
            text += " " * int(child.get(f"{ODF_TEXT}c", "1"))
        elif child.tag in (f"{ODF_TEXT}tab", f"{ODF_TEXT}line-break"):
            text += " "
        else:
            text += _odt_text(child)
        text += child.tail or ""
    return text


def _template_blocks() -> list[str]:
    """Every heading and paragraph of the current template, in its order, the empty ones included."""
    with zipfile.ZipFile(ODT) as odt:
        content = ElementTree.fromstring(odt.read("content.xml"))
    return [
        _normalized(_odt_text(element)) for element in content.iter() if element.tag in (f"{ODF_TEXT}p", f"{ODF_TEXT}h")
    ]


class _Blocks(HTMLParser):
    """The text of each heading, paragraph and list item of the body, and any text that is outside them."""

    BLOCKS = frozenset({"h1", "h2", "p", "li"})

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self.loose: list[str] = []
        self._in_body = False
        self._in_table = False
        self._open = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "body":
            self._in_body = True
        elif tag == "table":
            self._in_table = True
        elif tag in self.BLOCKS:
            self.blocks.append("")
            self._open = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "table":
            self._in_table = False
        elif tag in self.BLOCKS:
            self._open = False

    def handle_data(self, data: str) -> None:
        # The table of the quote is not in the .odt: its rows are compared apart.
        if self._in_table:
            return
        if self._open:
            self.blocks[-1] += data
        elif self._in_body and data.strip():
            self.loose.append(data)


def _blocks(contract: Contract, designer: Designer = DESIGNER) -> list[str]:
    """The text of the contract as composed, block by block."""
    parser = _Blocks()
    parser.feed(ContractPdfRenderer(designer).compose(contract))
    assert parser.loose == []
    return [_normalized(block) for block in parser.blocks]


def _items_after(blocks: list[str], opening: str, following: str) -> list[str]:
    """The blocks of a clause: those between the paragraph that opens with a text and the next heading."""
    start = next(index for index, block in enumerate(blocks) if block.startswith(opening))
    return blocks[start + 1 : blocks.index(following)]


def _reference_contract(*, is_rush: bool = False) -> Contract:
    job = reference_job()
    job.set_rush(is_rush)
    _, second, third = job.deliverables
    job.set_deliverable_note(second, "Vista de zona de baño")
    job.set_deliverable_note(third, "Vista de zona privada")
    return job.contract(date(2027, 2, 1))


RUSH_HEADING, TIME_FOR_CHANGES = "- Urgencias -", "El tiempo para cambios es de"


def _without_rush_clause(blocks: list[str]) -> list[str]:
    """Without the first "Urgencias", which is the one of the particular conditions; the general ones keep theirs."""
    start = blocks.index(RUSH_HEADING)
    return blocks[:start] + blocks[start + 2 :]


def _without_time_for_changes(blocks: list[str]) -> list[str]:
    [paragraph] = [block for block in blocks if block.startswith(TIME_FOR_CHANGES)]
    return [block for block in blocks if block != paragraph]


def _expected_blocks(*, is_rush: bool) -> list[str]:
    """The template with the data of the reference contract in its places: without the paragraph of the time for changes
    if it is of a rush job, and without the clause "Urgencias" of the particular conditions if it is not."""
    contract = _reference_contract(is_rush=is_rush)
    blocks = _template_blocks()
    template = _without_time_for_changes(blocks) if is_rush else _without_rush_clause(blocks)
    data = {
        "<Nombre y apellidos>": "Interiorismos García",
        "<Proyecto>": "Reforma para baño estrecho",
        "<Contrato>": "20260031",
        "<Fecha>": "01/02/2027",
        "<Importe>": "672,28 €" if is_rush else "448,18 €",
        "<Anticipo>": "336,14 €" if is_rush else "224,09 €",
        "<Último pago>": "336,14 €" if is_rush else "224,09 €",
        "<Comienzo del trabajo>": "05/02/2027",
        "<Plazo de realización>": "5 días laborables",
        "<Plazo de cambios>": "10 días laborables",
        "<Validez de presupuesto>": "03/03/2027",
        ODT_NAME: DESIGNER.name,
        ODT_EMAIL: DESIGNER.email,
        ODT_IBAN: DESIGNER.iban,
    }
    # The two lists are empty paragraphs of the template, after the paragraph that introduces each one.
    lists = {
        "A continuación se detallan": [f"{each.description} {each.note}".strip() for each in contract.deliverables],
        "Al final de esta cláusula": list(contract.required_documents),
    }
    expected: list[str] = []
    pending: list[str] = []
    for block in template:
        if not block:
            expected.extend(pending)
            pending = []
            continue
        for placeholder, value in data.items():
            block = block.replace(placeholder, value)
        expected.append(block)
        pending = next((items for start, items in lists.items() if block.startswith(start)), [])
    return expected


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
def test_the_text_is_that_of_the_current_template_with_the_data_of_the_job(is_rush: bool) -> None:
    """RF-24, RF-27, RF-34: CA-1 and CA-2, word for word, with each piece of data where the template has it. A rush job
    has the clause "Urgencias" in its particular conditions and no time for changes; any other, the opposite."""
    blocks = _blocks(_reference_contract(is_rush=is_rush))

    assert [block for block in blocks if block] == _expected_blocks(is_rush=is_rush)
    assert not [block for block in blocks if "<" in block]


def _parts(blocks: list[str]) -> tuple[list[str], list[str]]:
    """The particular conditions, with the header of the contract, and the general ones."""
    return blocks[: blocks.index("Presupuesto")], blocks[blocks.index("Condiciones generales del servicio") :]


def test_the_rest_of_the_text_does_not_depend_on_the_job_being_rush() -> None:
    """RF-27: CA-5, the contracts of two jobs that only differ in the mark, generated the same day."""
    particular, general = _parts(_blocks(_reference_contract()))
    another = replace(_reference_contract(is_rush=True), number=ContractNumber(2026, 32))
    rush_particular, rush_general = _parts(_blocks(another))

    assert rush_general == general
    assert general.count(RUSH_HEADING) == 1

    def without_data(blocks: list[str]) -> list[str]:
        return [
            re.sub(r"[0-9.]+,[0-9]{2} €", "<amount>", re.sub(r"2026003[12]", "<number>", block)) for block in blocks
        ]

    expected = without_data(_without_time_for_changes(particular))
    assert without_data(_without_rush_clause(rush_particular)) == expected


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
def test_every_title_of_a_clause_is_a_heading(is_rush: bool) -> None:
    """RNF-4: the check of the layout only keeps a heading with what follows it, so no title of a clause can be a
    paragraph."""
    html = ContractPdfRenderer(DESIGNER).compose(_reference_contract(is_rush=is_rush))

    titles = re.findall(r"<(\w+)[^>]*>\s*(- [^<]+ -)\s*<", html)

    assert [(tag, title) for tag, title in titles if tag != "h2"] == []
    # The general conditions have their own "Urgencias", whatever the job.
    assert [title for _, title in titles].count(RUSH_HEADING) == (2 if is_rush else 1)


def test_the_particular_conditions_of_a_rush_job_have_the_amounts_of_its_quote() -> None:
    """RF-27, RF-28: CA-4, the total and the two payments are the same in both parts."""
    contract = _reference_contract(is_rush=True)
    particular, _ = _parts(_blocks(contract))
    text, quote = " ".join(particular), dict(_quote_rows(contract))

    assert (quote["Total"], quote["Anticipo"], quote["Último pago"]) == ("672,28 €", "336,14 €", "336,14 €")
    assert f"El importe total del servicio es de {quote['Total']} (ver presupuesto" in text
    assert f"- Anticipo: Con un importe de {quote['Anticipo']}, que" in text
    assert f"Último pago: Se abonará el importe restante de {quote['Último pago']} al finalizar" in text


def test_a_rush_job_of_no_amount_has_the_rush_conditions() -> None:
    """RF-27: CA-3, with a surcharge of 0,00 € the clause is there too: the mark decides, not the amounts."""
    job = job_of_no_amount()
    job.set_rush(True)

    particular, _ = _parts(_blocks(job.contract(date(2027, 2, 1))))

    assert RUSH_HEADING in particular
    assert not [block for block in particular if block.startswith(TIME_FOR_CHANGES)]


def test_the_deposit_and_the_final_payment_go_each_in_its_place() -> None:
    """RF-24: with a total of an odd number of cents the two payments differ, and neither can take the other's place."""
    job = reference_job()
    job.set_hours(job.deliverables[0], "140-100", Decimal("1.01"))

    text = " ".join(_blocks(job.contract(date(2027, 2, 1))))

    assert "- Anticipo: Con un importe de 224,23 €" in text
    assert "Se abonará el importe restante de 224,22 €" in text


def test_the_conditions_to_start_are_a_numbered_list() -> None:
    """RF-24: the text refers to them by their numbers, as in the current template."""
    html = ContractPdfRenderer(DESIGNER).compose(_reference_contract())

    [numbered] = re.findall(r"<ol>(.*?)</ol>", html, re.DOTALL)

    assert numbered.count("<li>") == 3
    assert "El cliente habrá abonado el importe necesario" in numbered


def test_each_deliverable_goes_with_its_description_and_its_note_in_its_order() -> None:
    """RF-25: one item per deliverable, and the note at the end of the ones that have it."""
    contract = replace(
        _reference_contract(),
        deliverables=(
            ContractDeliverable("Perspectiva interior.", ""),
            ContractDeliverable("Perspectiva interior.", "Vista de zona de baño"),
            ContractDeliverable("Perspectiva exterior.", "Vista de zona privada"),
        ),
    )

    items = _items_after(_blocks(contract), "A continuación se detallan", "- Documentación requerida -")

    assert items == [
        "Perspectiva interior.",
        "Perspectiva interior. Vista de zona de baño",
        "Perspectiva exterior. Vista de zona privada",
    ]


def test_only_the_documents_of_the_job_go_in_the_order_of_the_catalog() -> None:
    """RF-26: the two documents of the reference job, added in the other order, and no other."""
    job = reference_job()
    job.remove_required_document(FLOOR_PLAN.description)
    job.add_required_document(FLOOR_PLAN)

    items = _items_after(
        _blocks(job.contract(date(2027, 2, 1))), "Al final de esta cláusula", "- Tarifa y forma de pago -"
    )

    assert items == [FLOOR_PLAN.description, ELEVATION_PLAN.description]


def test_a_deadline_of_a_single_day_is_written_in_singular() -> None:
    """RF-24: the text that goes with each deadline agrees with its number of days."""
    job = Job(ContractNumber(2026, 31))
    job.set_client_name("Interiorismos García")
    job.set_project_name("Reforma para baño estrecho")
    job.set_start_date(date(2027, 2, 5))
    job.add_required_document(FLOOR_PLAN)
    deliverable = job.add_deliverable(DeliverableType("Perspectiva", "Perspectiva.", (WORK_ORDERS["140-110"],)))
    job.set_hours(deliverable, "140-110", Decimal(8))

    text = " ".join(_blocks(job.contract(date(2027, 2, 1))))

    assert "es de 1 día laborable, que empezará a contar desde" in text
    assert "es de 2 días laborables, que empezarán a contar el mismo día" in text


def test_the_data_of_the_designer_are_those_of_its_file() -> None:
    """RF-33, RF-24: another designer's name, email and IBAN in every place, and no trace of the ones of the
    template."""
    text = " ".join(_blocks(_reference_contract()))

    assert (text.count(DESIGNER.name), text.count(DESIGNER.email), text.count(DESIGNER.iban)) == (4, 1, 1)
    for previous in (ODT_NAME, ODT_EMAIL, ODT_IBAN):
        assert previous not in text


def test_a_name_with_special_characters_goes_as_it_was_written() -> None:
    """RF-24, ADR-0023: the data are escaped when they go into the HTML, so they cannot change the text."""
    contract = replace(_reference_contract(), client_name="García & <Hijos>")

    html = ContractPdfRenderer(DESIGNER).compose(contract)

    assert "<Hijos>" not in html
    plain = _blocks(_reference_contract())
    assert _blocks(contract) == [block.replace("Interiorismos García", "García & <Hijos>") for block in plain]
    assert " ".join(_blocks(contract)).count("García & <Hijos>") == 4


def _without(data: Contract | QuoteSummary, missing: str) -> SimpleNamespace:
    return SimpleNamespace(**{field.name: getattr(data, field.name) for field in fields(data) if field.name != missing})


@pytest.mark.parametrize("missing", [field.name for field in fields(Contract)])
def test_a_missing_piece_of_data_stops_the_contract(missing: str) -> None:
    """RF-24, ADR-0023: the contract is not composed with a gap."""
    incomplete = _without(_reference_contract(), missing)

    with pytest.raises(UndefinedError):
        ContractPdfRenderer(DESIGNER).compose(incomplete)


@pytest.mark.parametrize(
    ("missing", "is_rush"),
    [
        (field.name, is_rush)
        for is_rush in (False, True)
        for field in fields(QuoteSummary)
        # The contract of a rush job does not write its time for changes.
        if not (is_rush and field.name == "revision_days")
    ],
)
def test_a_missing_value_of_the_quote_stops_the_contract(missing: str, is_rush: bool) -> None:
    """RF-24, RF-28, ADR-0023: nor with a gap in its quote, rush or not."""
    contract = _reference_contract(is_rush=is_rush)
    values = {field.name: getattr(contract, field.name) for field in fields(Contract)}
    incomplete = SimpleNamespace(**{**values, "quote_summary": _without(contract.quote_summary, missing)})

    with pytest.raises(UndefinedError):
        ContractPdfRenderer(DESIGNER).compose(incomplete)


@pytest.mark.parametrize("missing", [field.name for field in fields(QuoteLine)])
def test_a_missing_piece_of_a_line_of_the_quote_stops_the_contract(missing: str) -> None:
    """RF-28, ADR-0023: nor with a gap in one of its lines."""
    contract = _reference_contract()
    first, *others = contract.quote_summary.lines
    quote = replace(contract.quote_summary, lines=(_without(first, missing), *others))

    with pytest.raises(UndefinedError):
        ContractPdfRenderer(DESIGNER).compose(replace(contract, quote_summary=quote))


def _quote_rows(contract: Contract) -> list[tuple[str, ...]]:
    """Every row of the table of the quote, from its header, with the text of each cell."""
    [table] = re.findall(r"<table[^>]*>(.*?)</table>", ContractPdfRenderer(DESIGNER).compose(contract), re.DOTALL)
    return [
        tuple(_normalized(unescape(cell)) for cell in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.DOTALL))
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.DOTALL)
    ]


def test_the_table_of_the_quote_has_no_text_outside_its_cells() -> None:
    """RF-28: what the client reads in the table is what its rows say, so no other text can slip into it."""
    html = ContractPdfRenderer(DESIGNER).compose(_reference_contract())

    [table] = re.findall(r"<table[^>]*>(.*?)</table>", html, re.DOTALL)
    outside = re.sub(r"<t([hd])\b[^>]*>.*?</t\1>", "", table, flags=re.DOTALL)

    assert re.sub(r"<[^>]*>", "", outside).strip() == ""


def test_the_quote_has_a_line_per_deliverable_and_from_them_reaches_the_total() -> None:
    """RF-28, RF-17: the whole table of the reference job, with its payments and deadlines and no rush surcharge."""
    interior = DeliverableType(
        "Perspectiva peatonal interior",
        "Perspectiva peatonal interior a una resolución de 2160 px de alto",
        (WORK_ORDERS["140-110"],),
    )
    job = reference_job()
    added = job.add_deliverable(interior)
    job.set_deliverable_note(added, "Vista de zona de baño")
    job.set_hours(added, "140-110", Decimal(1))

    rows = _quote_rows(job.contract(date(2027, 2, 1)))

    assert rows == [
        ("Concepto", "Importe"),
        ("Perspectiva frontal desde la puerta 4K", "159,40 €"),
        ("Perspectiva baño 4K", "117,60 €"),
        ("Perspectiva inodoro 4K", "93,40 €"),
        ("Perspectiva peatonal interior. Vista de zona de baño", "7,00 €"),
        ("Subtotal", "377,40 €"),
        ("IVA (21 %)", "79,25 €"),
        ("Total", "456,65 €"),
        ("Anticipo", "228,33 €"),
        ("Último pago", "228,32 €"),
        ("Plazo de realización", "5 días laborables"),
        ("Plazo de cambios", "10 días laborables"),
    ]


def test_the_contract_has_the_amounts_of_the_agreed_rate_and_no_rate() -> None:
    """RF-16, RF-28: CA-10 of E6-H1, the reference job with the 140-100 at 30 €/h."""
    job = reference_job()
    job.set_rate("140-100", Decimal(30))
    contract = job.contract(date(2027, 2, 1))

    amounts = [row[-1] for row in _quote_rows(contract)]
    for amount in ("167,40 €", "121,60 €", "95,00 €", "464,64 €"):
        assert amount in amounts
    text = " ".join(_blocks(contract))
    for rate in ("€/h", "30,00", "22,00", "7,00 €"):
        assert rate not in text


def test_the_quote_of_a_rush_job_has_its_surcharge_and_no_time_for_changes() -> None:
    """RF-28, RF-17, RF-37: CA-2 and CA-3, the whole table of the reference job marked as rush."""
    rows = _quote_rows(_reference_contract(is_rush=True))

    assert rows == [
        ("Concepto", "Importe"),
        ("Perspectiva frontal desde la puerta 4K", "159,40 €"),
        ("Perspectiva baño 4K. Vista de zona de baño", "117,60 €"),
        ("Perspectiva inodoro 4K. Vista de zona privada", "93,40 €"),
        ("Subtotal", "370,40 €"),
        ("Recargo por urgencia (50 %)", "185,20 €"),
        ("IVA (21 %)", "116,68 €"),
        ("Total", "672,28 €"),
        ("Anticipo", "336,14 €"),
        ("Último pago", "336,14 €"),
        ("Plazo de realización", "5 días laborables"),
    ]


def test_a_rush_surcharge_of_no_amount_has_its_row() -> None:
    """RF-28: CA-3, in a rush job with all its hours at 0,00 €/h it is written as 0,00 €."""
    job = job_of_no_amount()
    job.set_rush(True)

    rows = _quote_rows(job.contract(date(2027, 2, 1)))

    assert ("Recargo por urgencia (50 %)", "0,00 €") in rows
    assert "Plazo de cambios" not in [concept for concept, _ in rows]


def test_a_deliverable_of_no_amount_has_its_row() -> None:
    """RF-28: its amount is written as 0,00 €."""
    job = reference_job()
    free = WorkOrder("140-107", "Sin coste", Decimal("0.00"), 11)
    added = job.add_deliverable(DeliverableType("Sin coste", "Sin coste.", (free,)))
    job.set_hours(added, "140-107", Decimal(1))

    assert ("Sin coste", "0,00 €") in _quote_rows(job.contract(date(2027, 2, 1)))


def test_a_short_name_and_a_note_with_special_characters_go_in_the_quote_as_they_were_written() -> None:
    """RF-28, ADR-0023: neither of them can change the table."""
    job = reference_job()
    free = WorkOrder("140-107", "Sin coste", Decimal("0.00"), 11)
    added = job.add_deliverable(DeliverableType('Baño & <aseo> "A"', "Baño.", (free,)))
    job.set_deliverable_note(added, 'Ducha & <plato> "B"')
    job.set_hours(added, "140-107", Decimal(1))

    contract = job.contract(date(2027, 2, 1))
    html = ContractPdfRenderer(DESIGNER).compose(contract)

    assert "<aseo>" not in html
    assert "<plato>" not in html
    assert ('Baño & <aseo> "A". Ducha & <plato> "B"', "0,00 €") in _quote_rows(contract)


def test_the_contract_shows_nothing_of_the_estimate() -> None:
    """RF-28: no code, description, hours nor rate of a work order, anywhere in the HTML."""
    secret = WorkOrder("987-654", "Trabajo reservado", Decimal("23.71"), 99)
    job = reference_job()
    for deliverable in job.deliverables:
        job.remove_deliverable(deliverable)
    added = job.add_deliverable(DeliverableType("Perspectiva", "Perspectiva.", (secret,)))
    job.set_hours(added, "987-654", Decimal("3.37"))

    html = ContractPdfRenderer(DESIGNER).compose(job.contract(date(2027, 2, 1)))

    for hidden in ("987-654", "Trabajo reservado", "3,37", "3.37", "23,71", "23.71"):
        assert hidden not in html


# In CSS pixels, the unit of the boxes of Page.anchors: the margins of 2 cm and the width of the logo, 7.5 cm.
MARGIN = 2 / 2.54 * 96
LOGO_WIDTH = 7.5 / 2.54 * 96
# A client, a project and a note of the longest sizes, as one word and with spaces.
LONG_DATA = {
    "with spaces": ("Estudio de Arquitectura " * 5, "Reforma integral de casa " * 5, "Vista de la zona norte " * 7),
    "one word": ("W" * 100, "M" * 100, "N" * 140),
}


def _quote_of(contract: Contract, short_names: list[str], note: str) -> QuoteSummary:
    """The quote of that contract with those lines, all of them with the same note and a long amount."""
    lines = tuple(QuoteLine(name, note, Decimal("1234.56")) for name in short_names)
    return replace(contract.quote_summary, lines=lines)


def _long_contract(deliverables: int, words: str, *, is_rush: bool = False) -> Contract:
    """A contract with every document of the sample catalog and the longest names and notes."""
    catalog = load_configuration(None, ROOT / "config-sample").catalog
    client_name, project_name, note = LONG_DATA[words]
    types = [catalog.deliverable_types[index % len(catalog.deliverable_types)] for index in range(deliverables)]
    reference = _reference_contract(is_rush=is_rush)
    return replace(
        reference,
        client_name=client_name[:100],
        project_name=project_name[:100],
        quote_summary=_quote_of(reference, [each.short_name for each in types], note[:140]),
        deliverables=tuple(ContractDeliverable(each.description, note[:140]) for each in types),
        required_documents=tuple(document.description for document in catalog.required_document_types),
    )


def _annotated(contract: Contract, style: str) -> str:
    """The composed contract with an anchor in each heading, paragraph, list item and image, and in each long piece of
    data: the box of a block does not grow with a word that does not fit in it, and that of a span does."""
    html = ContractPdfRenderer(DESIGNER).compose(contract)
    data = {contract.client_name, contract.project_name, *(each.note for each in contract.deliverables)} - {""}
    for value in data:
        html = html.replace(value, f'<span class="data-value">{value}</span>')
    count = iter(range(len(html)))
    html = re.sub(
        r'<(h1|h2|p|li|img|table|tr|td)\b|<span class="data-value"', lambda tag: f'{tag[0]} id="a{next(count)}"', html
    )
    return html.replace("</head>", f"<style>{style}</style></head>")


def _layout(contract: Contract, style: str = "", designer: Designer = DESIGNER) -> Document:
    return ContractPdfRenderer(designer).layout(_annotated(contract, style))


def _outside_margins(document: Document) -> list[str]:
    return [
        f"page {number}: {name} at {box}"
        for number, page in enumerate(document.pages, start=1)
        for name, box in page.anchors.items()
        if box[0] < MARGIN - 1
        or box[1] < MARGIN - 1
        or box[2] > page.width - MARGIN + 1
        or box[3] > page.height - MARGIN + 1
    ]


def _lonely_headings(document: Document, html: str) -> list[str]:
    """The headings whose last page is not the one where what follows them starts."""
    blocks = re.findall(r'<(h1|h2|p|li) id="(a[0-9]+)"', html)
    pages: dict[str, list[int]] = {}
    for number, page in enumerate(document.pages, start=1):
        for name in page.anchors:
            pages.setdefault(name, []).append(number)
    return [
        f"{name} on page {pages[name][-1]}, what follows on {pages[following][0]}"
        for (tag, name), (_, following) in itertools.pairwise(blocks)
        if tag in ("h1", "h2") and pages[name][-1] != pages[following][0]
    ]


def _sweep(contract: Contract, style: str = "") -> Iterator[tuple[list[str], list[str]]]:
    """The defects of each layout of the contract, with a band of growing height over each section, which moves the page
    breaks: the texts outside the margins and the lonely headings. Each layout is made only when it is asked for."""
    # Up to what still leaves room, in the page where a section starts, for its two headings and two lines: with a
    # higher band there would be nowhere to break, which no contract does.
    for height in range(0, 860, 30):
        band = f"{style} h1 {{ padding-top: {height}px }}"
        html = _annotated(contract, band)
        document = ContractPdfRenderer(DESIGNER).layout(html)
        yield _outside_margins(document), _lonely_headings(document, html)


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
@pytest.mark.parametrize("words", list(LONG_DATA))
@pytest.mark.parametrize("deliverables", [1, 10])
def test_no_text_is_outside_the_margins_and_no_heading_is_alone(deliverables: int, words: str, is_rush: bool) -> None:
    """RNF-4: rush or not, with 1 and 10 deliverables, the 6 documents and the longest names and notes, wherever the
    pages break."""
    layouts = list(_sweep(_long_contract(deliverables, words, is_rush=is_rush)))

    assert [each for outside, _ in layouts for each in outside] == []
    assert [each for _, lonely in layouts for each in lonely] == []


def test_the_check_of_the_layout_sees_a_heading_alone() -> None:
    """RNF-4: the control of the test above; letting a page break after a heading leaves some alone."""
    layouts = _sweep(_long_contract(10, "with spaces"), "h1, h2 { break-after: auto }")

    assert any(lonely for _, lonely in layouts)


def test_the_check_of_the_layout_sees_text_outside_the_margins() -> None:
    """RNF-4: the control of the test above; without cutting the words, a long one goes past the margin."""
    document = _layout(_long_contract(1, "one word"), "body { overflow-wrap: normal }")

    assert _outside_margins(document)


# In CSS pixels: the room to sign above each name.
SIGNING_WIDTH, SIGNING_HEIGHT = 7.5 / 2.54 * 96, 2.5 / 2.54 * 96
Box = tuple[float, float, float, float]


def _signed(designer: Designer, contract: Contract) -> tuple[Document, Box, Box, Box]:
    """The laid out contract of a designer and, in its last page, the boxes of the signature and of the lines with the
    names of the client and of the designer."""
    html = _annotated(contract, "")
    [signature] = re.findall(r'<img id="(a[0-9]+)" src="signature.png"', html)
    [client] = re.findall(r'<p id="(a[0-9]+)">Cliente: ', html)
    [name] = re.findall(r'<p id="(a[0-9]+)">Diseñador: ', html)
    document = ContractPdfRenderer(designer).layout(html)
    anchors = document.pages[-1].anchors
    return document, anchors[signature], anchors[client], anchors[name]


def _texts_under(document: Document, area: Box) -> list[str]:
    """The pieces of text of the last page that share some of that area."""
    left, top, right, bottom = area
    return [
        box.text
        for box in document.pages[-1]._page_box.descendants()
        if hasattr(box, "text")
        and box.position_x < right - 0.5
        and box.position_x + box.width > left + 0.5
        and box.position_y < bottom - 0.5
        and box.position_y + box.height > top + 0.5
    ]


def _clipping_around_the_signature(document: Document) -> list[str]:
    """The boxes around the signature that cut what goes past their edges. Its own box keeps its size when one of them
    does, so the measures of the image do not show it."""
    found: list[list[str]] = []

    def walk(box: object, around: list) -> None:
        element = getattr(box, "element", None)
        if element is not None and element.get("src") == "signature.png":
            found.append([each.element_tag for each in around if each.style["overflow"] != "visible"])
            return
        for child in getattr(box, "children", ()):
            walk(child, [*around, box])

    walk(document.pages[-1]._page_box, [])
    [clipping] = found
    return clipping


def _image_sizes(document: Document) -> set[tuple[int, int]]:
    """The size in pixels of each image embedded in the PDF."""
    pdf = document.write_pdf(uncompressed_pdf=True)
    return {
        (int(width), int(height))
        for width, height in zip(
            re.findall(rb"/Width ([0-9]+)", pdf), re.findall(rb"/Height ([0-9]+)", pdf), strict=True
        )
    }


def _sample_designer() -> Designer:
    return load_configuration(None, ROOT / "config-sample").designer


@pytest.mark.parametrize(
    "designer", [_sample_designer(), replace(DESIGNER, signature=png(500, 100))], ids=["sample", "own"]
)
def test_the_signature_of_the_designer_goes_above_their_name(designer: Designer) -> None:
    """RF-30, RF-33: the one of the designer of the contract, in their half and not in that of the client."""
    signature = designer.signature
    assert isinstance(signature, bytes)
    size = struct.unpack(">II", signature[16:24])

    document, (left, top, right, bottom), client, name = _signed(designer, _reference_contract())

    middle = document.pages[-1].width / 2
    assert left >= middle
    assert left == pytest.approx(name[0], abs=0.5)
    assert client[2] <= middle + 0.5
    # Right above the name, and with the same room for the client to sign.
    assert bottom == pytest.approx(name[1], abs=0.5)
    assert client[1] == pytest.approx(name[1], abs=0.5)
    assert (right - left) / (bottom - top) == pytest.approx(size[0] / size[1], rel=0.01)
    assert size in _image_sizes(document)


@pytest.mark.parametrize("words", list(LONG_DATA))
@pytest.mark.parametrize(
    ("pixels", "shown"),
    [((360, 120), (7.5, 2.5)), ((4000, 1000), (7.5, 1.875)), ((600, 1200), (1.25, 2.5))],
    ids=["360x120", "4000x1000", "600x1200"],
)
def test_a_signature_of_any_size_fits_without_being_deformed(
    pixels: tuple[int, int], shown: tuple[float, float], words: str
) -> None:
    """RF-30, RNF-4: CA-6, with its proportions, within its room and the margins, and over no text, also with a client
    of 100 letters."""
    designer = replace(DESIGNER, signature=png(*pixels))

    document, box, _, _ = _signed(designer, _long_contract(1, words))

    left, top, right, bottom = box
    assert (right - left, bottom - top) == pytest.approx((shown[0] / 2.54 * 96, shown[1] / 2.54 * 96), abs=0.5)
    assert right - left <= SIGNING_WIDTH + 0.5
    assert bottom - top <= SIGNING_HEIGHT + 0.5
    assert _outside_margins(document) == []
    assert _texts_under(document, box) == []
    assert _clipping_around_the_signature(document) == []


def test_the_check_of_the_signature_sees_one_over_a_text() -> None:
    """RNF-4: the control of the test above; raised out of its room, it covers the text of the clause."""
    html = _annotated(_reference_contract(), ".signing img { bottom: 2.5cm !important }")
    [signature] = re.findall(r'<img id="(a[0-9]+)" src="signature.png"', html)

    document = ContractPdfRenderer(DESIGNER).layout(html)

    assert _texts_under(document, document.pages[-1].anchors[signature])


def test_the_check_of_the_signature_sees_one_that_is_cut() -> None:
    """RNF-4: the control of the test above; in a narrower room that hides what does not fit, it is not seen whole."""
    document = _layout(_reference_contract(), ".signing { overflow: hidden; width: 4cm }")

    assert _clipping_around_the_signature(document) == ["div"]


def test_a_small_signature_is_not_enlarged() -> None:
    """RF-30: it is shown with the size it has."""
    designer = replace(DESIGNER, signature=png(40, 10))

    _, (left, top, right, bottom), _, name = _signed(designer, _reference_contract())

    assert (right - left, bottom - top) == pytest.approx((40, 10), abs=0.5)
    assert bottom == pytest.approx(name[1], abs=0.5)


@pytest.mark.parametrize("problem", list(SignatureProblem))
def test_without_a_signature_the_contract_is_not_rendered(problem: SignatureProblem) -> None:
    """RF-30, ADR-0009: it stops instead of leaving a gap."""
    renderer = ContractPdfRenderer(replace(DESIGNER, signature=problem))

    with pytest.raises(FatalURLFetchingError):
        renderer.render(_reference_contract())


def _conformity_pages(document: Document, html: str) -> dict[str, list[int]]:
    """The pages of each part of the clause "Conformidad": its heading, its text, the signature and the two names."""
    patterns = {
        "heading": r'<h2 id="(a[0-9]+)">- Conformidad -</h2>',
        "text": r'<p id="(a[0-9]+)">Mediante la firma del presente contrato',
        "signature": r'<img id="(a[0-9]+)" src="signature.png"',
        "client": r'<p id="(a[0-9]+)">Cliente: ',
        "designer": r'<p id="(a[0-9]+)">Diseñador: ',
    }
    pages: dict[str, list[int]] = {}
    for part, pattern in patterns.items():
        [name] = re.findall(pattern, html)
        pages[part] = [number for number, page in enumerate(document.pages) if name in page.anchors]
    return pages


def _split_conformities(designer: Designer, contract: Contract, style: str = "") -> Iterator[dict[str, list[int]]]:
    """The layouts that leave the clause "Conformidad" in two pages, with a band of growing height over each section,
    which moves the page breaks. Each layout is made only when it is asked for."""
    for height in range(0, 860, 30):
        html = _annotated(contract, f"{style} h1 {{ padding-top: {height}px }}")
        pages = _conformity_pages(ContractPdfRenderer(designer).layout(html), html)
        if len({tuple(numbers) for numbers in pages.values()}) != 1 or len(pages["heading"]) != 1:
            yield pages


@pytest.mark.parametrize("deliverables", range(1, 11))
def test_the_conformity_clause_is_whole_in_one_page(deliverables: int) -> None:
    """RNF-4: CA-7, with 1 to 10 deliverables and notes of 140 characters."""
    html = _annotated(_long_contract(deliverables, "with spaces"), "")

    pages = _conformity_pages(ContractPdfRenderer(DESIGNER).layout(html), html)

    assert len(pages["heading"]) == 1
    assert all(numbers == pages["heading"] for numbers in pages.values()), pages


@pytest.mark.parametrize("pixels", [(360, 120), (4000, 1000), (600, 1200)], ids=["360x120", "4000x1000", "600x1200"])
def test_the_conformity_clause_is_not_split_wherever_it_falls(pixels: tuple[int, int]) -> None:
    """RNF-4: at the end of a page it goes whole, with its heading, to the next one, whatever the size of the
    signature."""
    designer = replace(DESIGNER, signature=png(*pixels))

    assert list(_split_conformities(designer, _long_contract(1, "with spaces"))) == []


def test_the_check_of_the_conformity_clause_sees_it_split() -> None:
    """RNF-4: the control of the test above; without the rule that keeps it together, some bands split it."""
    contract = _long_contract(1, "with spaces")

    assert any(_split_conformities(DESIGNER, contract, ".conformity { break-inside: auto !important }"))


@pytest.mark.parametrize("is_rush", [False, True], ids=["not rush", "rush"])
@pytest.mark.parametrize("words", list(LONG_DATA))
@pytest.mark.parametrize("deliverables", range(1, 11))
def test_the_complete_contract_passes_every_check_of_its_layout(deliverables: int, words: str, is_rush: bool) -> None:
    """RNF-4, ADR-0023: CA-6, rush or not, from 1 to 10 deliverables with notes of 140 characters, every document and the
    longest names, all the checks at once on the same contract, signature included. The control of each check is next to
    it."""
    document, html = _laid_out(_long_contract(deliverables, words, is_rush=is_rush))

    assert _outside_margins(document) == []
    assert _lonely_headings(document, html) == []
    quote = _quote_pages(document, html)
    assert len(quote["table"]) == 1
    assert quote["title"] == quote["validity"] == quote["table"]
    assert _texts(document).count("1.234,56 €") == deliverables
    conformity = _conformity_pages(document, html)
    assert len(conformity["heading"]) == 1
    assert all(numbers == conformity["heading"] for numbers in conformity.values()), conformity
    [signature] = re.findall(r'<img id="(a[0-9]+)" src="signature.png"', html)
    assert _texts_under(document, document.pages[-1].anchors[signature]) == []


@pytest.mark.parametrize("title", ["Presupuesto", "Condiciones generales del servicio"])
def test_a_section_of_the_current_template_starts_a_page(title: str) -> None:
    """RF-24: the budget and the general conditions start a page, as in the current contract."""
    html = _annotated(_reference_contract(), "")
    [heading] = re.findall(rf'<h1 id="(a[0-9]+)"[^>]*>{title}</h1>', html)

    pages = ContractPdfRenderer(DESIGNER).layout(html).pages

    [page] = [page for page in pages if heading in page.anchors]
    assert page is not pages[0]
    assert page.anchors[heading][1] == min(box[1] for box in page.anchors.values())


def test_the_logo_is_that_of_the_template_whole_and_with_its_proportions() -> None:
    """RF-24: the same file, at the top right of the first page, 7.5 cm wide and not deformed."""
    with zipfile.ZipFile(ODT) as odt:
        [picture] = [name for name in odt.namelist() if name.startswith("Pictures/")]
        original = odt.read(picture)
    assert (ROOT / "contractmaker" / "contract_pdf" / "logo.png").read_bytes() == original

    html = _annotated(_reference_contract(), "")
    [logo] = re.findall(r'<img id="(a[0-9]+)" src="logo.png"', html)
    document = ContractPdfRenderer(DESIGNER).layout(html)

    first, *others = document.pages
    left, top, right, bottom = first.anchors[logo]
    assert right - left == pytest.approx(LOGO_WIDTH, abs=0.5)
    assert (right - left) / (bottom - top) == pytest.approx(755 / 200, rel=0.01)
    assert right == pytest.approx(first.width - MARGIN, abs=0.5)
    assert top == pytest.approx(MARGIN, abs=0.5)
    assert not [page for page in others if logo in page.anchors]
    assert b"/Subtype /Image" in document.write_pdf(uncompressed_pdf=True)


def test_the_contract_is_rendered_as_a_pdf_in_the_fonts_of_the_current_one() -> None:
    """RF-24, ADR-0023: Liberation Serif, and Liberation Sans in the titles."""
    renderer = ContractPdfRenderer(DESIGNER)

    pdf = renderer.render(_reference_contract())

    assert pdf.startswith(b"%PDF-")
    fonts = renderer.layout(renderer.compose(_reference_contract())).write_pdf(uncompressed_pdf=True)
    assert b"Liberation-Serif" in fonts
    assert b"Liberation-Sans" in fonts
    assert b"Liberation-Mono" not in fonts


@pytest.mark.parametrize(
    "address",
    [
        (ROOT / "config-sample" / "firma.png").as_uri(),
        "../../config-sample/firma.png",
        "http://127.0.0.1:9/logo.png",
        "data:image/png;base64,iVBORw0KGgo=",
    ],
)
def test_nothing_outside_the_package_of_the_contract_is_read(address: str) -> None:
    """ADR-0023: a second barrier behind the escaping of the data, which stops the contract."""
    with pytest.raises(FatalURLFetchingError):
        ContractPdfRenderer(DESIGNER).layout(f'<img src="{address}">')


def test_an_address_of_another_protocol_is_not_requested_even_with_a_path_of_the_package() -> None:
    """ADR-0023: only files are read. The server would answer, so the refusal is not a failed connection."""
    requested: list[str] = []
    logo = ROOT / "contractmaker" / "contract_pdf" / "logo.png"

    class _Logo(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            requested.append(self.path)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.end_headers()
            self.wfile.write(logo.read_bytes())

    with HTTPServer(("127.0.0.1", 0), _Logo) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            with pytest.raises(FatalURLFetchingError):
                ContractPdfRenderer(DESIGNER).layout(
                    f'<img src="http://127.0.0.1:{server.server_port}{logo.as_posix()}">'
                )
        finally:
            server.shutdown()
            thread.join()

    assert requested == []


NOTES = {
    "normal": "Vista de la zona norte " * 7,
    "capitals": "VISTA DE LA ZONA NORTE " * 7,
    "one word": "W" * 140,
}


def _quote_contract(deliverables: int, note: str, short_name: str | None = None) -> Contract:
    """A contract whose lines all have that note and, by default, the longest short name of the sample catalog."""
    catalog = load_configuration(None, ROOT / "config-sample").catalog
    name = short_name or max((each.short_name for each in catalog.deliverable_types), key=len)
    reference = _reference_contract()
    return replace(reference, quote_summary=_quote_of(reference, [name] * deliverables, note[:140]))


def _quote_pages(document: Document, html: str) -> dict[str, list[int]]:
    """The pages of the title of the quote, of the sentence of its validity and of its table."""
    [start] = re.findall(r'<h1 id="(a[0-9]+)"[^>]*>Presupuesto</h1>\s*<p id="(a[0-9]+)"', html)
    [table] = re.findall(r'<table id="(a[0-9]+)"', html)
    return {
        part: [number for number, page in enumerate(document.pages) if name in page.anchors]
        for part, name in zip(("title", "validity", "table"), (*start, table), strict=True)
    }


def _laid_out(contract: Contract, style: str = "") -> tuple[Document, str]:
    html = _annotated(contract, style)
    return ContractPdfRenderer(DESIGNER).layout(html), html


def _texts(document: Document) -> list[str]:
    """Each piece of text as it is laid out: one that is cut into two lines comes as two."""
    return [box.text for page in document.pages for box in page._page_box.descendants() if hasattr(box, "text")]


@pytest.mark.parametrize("note", list(NOTES))
@pytest.mark.parametrize("deliverables", range(1, 11))
def test_the_quote_is_whole_in_one_page(deliverables: int, note: str) -> None:
    """RNF-4: its title, its validity and its table in the same page, within the margins, and no amount cut."""
    document, html = _laid_out(_quote_contract(deliverables, NOTES[note]))

    pages = _quote_pages(document, html)
    assert len(pages["table"]) == 1
    assert pages["title"] == pages["validity"] == pages["table"]
    assert _outside_margins(document) == []
    assert _texts(document).count("1.234,56 €") == deliverables


def test_the_check_of_the_quote_sees_one_that_does_not_fit_its_page() -> None:
    """RNF-4: the control of the test above; with the size of the text of the contract it does not fit."""
    document, html = _laid_out(_quote_contract(10, NOTES["one word"]), ".quote { font-size: 12pt }")

    pages = _quote_pages(document, html)
    assert pages["table"] != pages["title"]


def test_an_amount_is_not_cut_even_next_to_a_very_wide_concept() -> None:
    """RNF-4: with a short name of the designer far longer than the sample ones and a note that is one word."""
    contract = _quote_contract(1, NOTES["one word"], short_name="Perspectiva peatonal interior " * 9)

    document, _ = _laid_out(contract)
    assert "1.234,56 €" in _texts(document)
    # Without the rule it would be cut: the concept is wide enough for the test to mean something.
    cut, _ = _laid_out(contract, ".quote td { white-space: normal !important }")
    assert "1.234,56 €" not in _texts(cut)


def test_a_table_that_does_not_fit_under_its_title_is_not_split() -> None:
    """RNF-4: with a short name of the designer far longer than the sample ones, the table goes whole to the next
    page."""
    contract = _quote_contract(10, NOTES["normal"], short_name="Perspectiva peatonal interior " * 12)

    document, html = _laid_out(contract)
    pages = _quote_pages(document, html)
    assert len(pages["table"]) == 1
    assert pages["table"] == [pages["title"][0] + 1]
    # Without the rule it would be split: the name is long enough for the test to mean something.
    split, html = _laid_out(contract, ".quote { break-inside: auto !important }")
    assert len(_quote_pages(split, html)["table"]) == 2
