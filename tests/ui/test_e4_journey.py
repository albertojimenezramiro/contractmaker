"""The journey that ends epic E4, from the home page to the contracts and the job on disk: a job is marked as rush and
its turnaround agreed, and then it is unmarked."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from nicegui import ui
from nicegui.testing import User
from nicegui.testing.user_interaction import UserInteraction

from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.required_document_list import RequiredDocumentList
from tests.reference_jobs import job_20240024
from tests.ui.conftest import Composed, set_clock
from tests.ui.estimate_steps import add_deliverable, add_work_order, press_rush_mark, rows, texts, write_hours

INTERIOR = "Perspectiva peatonal interior"
# 01/02/2027 at noon in Spain, the date of the contracts.
TODAY = datetime(2027, 2, 1, 11, 0, tzinfo=UTC)
# Subtotal, surcharge if the job is rush, VAT, total, deposit and final payment.
AMOUNTS = ["370,40 €", "77,78 €", "448,18 €", "224,09 €", "224,09 €"]
RUSH_AMOUNTS = ["370,40 €", "185,20 €", "116,68 €", "672,28 €", "336,14 €", "336,14 €"]
RUSH_HEADING = "- Urgencias -"
# Only in the clause of the particular conditions: the general ones have their own "Urgencias", whatever the job.
RUSH_CLAUSE = "Debido al carácter de urgencia del servicio"
SURCHARGE = "Recargo por urgencia (50 %) 185,20 €"


def _amounts(user: User) -> list[str]:
    [block] = user.find(JobAmounts).elements
    return texts(block)[2::2]


def _deadlines(user: User) -> list[str]:
    """Total of hours, turnaround and time for revisions."""
    [block] = user.find(JobDeadlines).elements
    return texts(block)[2:7:2]


def _agree_turnaround(user: User, text: str) -> None:
    [field] = user.find(kind=ui.input, content="Plazo acordado (días laborables)").elements
    field.value = text
    UserInteraction(user, {field}, None).trigger("blur")


def _press(user: User, text: str) -> None:
    user.find(kind=ui.button, content=text).click()


def _stored(data_dir: Path) -> Job:
    """What a tool started again would read: a new repository on the same directory."""
    repository = SqliteJobRepository(data_dir)
    [job] = repository.list_jobs()
    repository.close()
    return job


async def test_the_designer_prepares_a_rush_quote_and_then_takes_the_urgency_away(
    user: User, data_dir: Path, output_dir: Path, composed: Composed, monkeypatch: pytest.MonkeyPatch
) -> None:
    """N-FUN-3, RF-13, RF-27, RF-37, RF-38: the end of E4. Marked as rush, the total has the surcharge of 50 %, there
    is no time for changes, the designer agrees the turnaround and the PDF has the clause "Urgencias". Unmarked, the
    surcharge and the clause go."""
    set_clock(monkeypatch, TODAY)
    await user.open("/")
    for label, text in (
        ("Cliente", "Interiorismos García"),
        ("Proyecto", "Reforma para baño estrecho"),
        ("Fecha de comienzo", "05/02/2027"),
    ):
        [field] = user.find(kind=ui.input, content=label).elements
        field.value = text
    _press(user, "Crear encargo")
    await user.should_see("← Encargos")
    for position, deliverable in enumerate(job_20240024().deliverables):
        add_deliverable(user, INTERIOR)
        for line in deliverable.estimate_lines:
            code = line.work_order.code
            if code not in rows(user, position):
                add_work_order(user, position, code)
            write_hours(user, position, code, line.hours)
    [documents] = user.find(RequiredDocumentList).elements
    first = next(each for each in documents.descendants() if isinstance(each, ui.checkbox))
    UserInteraction(user, {first}, None).click()
    assert (_amounts(user), _deadlines(user)) == (AMOUNTS, ["33,2 horas", "5 días laborables", "10 días laborables"])

    press_rush_mark(user)

    assert (_amounts(user), _deadlines(user)) == (
        RUSH_AMOUNTS,
        ["33,2 horas", "5 días laborables", "0 días laborables"],
    )

    _agree_turnaround(user, "3")

    assert _deadlines(user) == ["33,2 horas", "3 días laborables", "0 días laborables"]

    _press(user, "Generar contrato")

    text = composed.text
    assert (text.count(RUSH_HEADING), RUSH_CLAUSE in text, SURCHARGE in text) == (2, True, True)
    assert "3 días laborables, que empezarán a contar" in text
    assert "672,28 €" in text
    assert "El tiempo para cambios es de" not in text
    [pdf] = output_dir.iterdir()
    assert pdf.read_bytes().startswith(b"%PDF")
    stored = _stored(data_dir)
    assert (stored.status, stored.is_rush, stored.total()) == (JobStatus.PDF_GENERATED, True, Decimal("672.28"))
    assert (stored.turnaround_days(), stored.revision_days()) == (3, 0)

    _press(user, "Poner en preparación")
    press_rush_mark(user)

    assert (_amounts(user), _deadlines(user)) == (AMOUNTS, ["33,2 horas", "5 días laborables", "10 días laborables"])

    composed.forget()
    _press(user, "Generar contrato")

    text = composed.text
    assert (text.count(RUSH_HEADING), RUSH_CLAUSE in text, "Recargo por urgencia" in text) == (1, False, False)
    assert "5 días laborables, que empezarán a contar" in text
    assert "El tiempo para cambios es de 10 días laborables" in text
    assert "448,18 €" in text
    stored = _stored(data_dir)
    assert (stored.status, stored.is_rush, stored.total()) == (JobStatus.PDF_GENERATED, False, Decimal("448.18"))
    assert (stored.turnaround_days(), stored.revision_days()) == (5, 10)
