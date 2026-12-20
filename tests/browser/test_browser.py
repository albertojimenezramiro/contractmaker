"""What only a real browser sees, which the `User` fixture of NiceGUI cannot (ADR-0021)."""

from collections.abc import Callable
from pathlib import Path

from playwright.sync_api import Page, expect

from contractmaker.configuration.loader import load_configuration
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Deliverable, Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"
INTERIOR = "Perspectiva peatonal interior"


def _stored(data_dir: Path, number: int = 31) -> Job:
    repository = SqliteJobRepository(data_dir)
    job = repository.get(ContractNumber(2026, number))
    repository.close()
    return job


def _job_with_six_deliverables_and_all_the_documents() -> Job:
    job = Job(
        ContractNumber(2026, 31),
        "Interiorismos García",
        "Reforma para baño estrecho",
        deliverables=[Deliverable(INTERIOR, "...", f"Nota {position}") for position in range(1, 7)],
    )
    for document in load_configuration(None, SAMPLE_DIR).catalog.required_document_types:
        job.add_required_document(document)
    return job


def test_a_double_click_on_remove_takes_away_only_one_deliverable(
    start_app: Callable[..., str], new_page: Callable[..., Page], data_dir: Path
) -> None:
    """RF-9, E1-H4 AR-1: when the row goes, the one below comes under the cursor; the second click must not remove it."""
    page = new_page()
    page.goto(start_app(_job_with_six_deliverables_and_all_the_documents()) + "/encargo/20260031")
    buttons = page.get_by_role("button", name="Quitar")
    expect(buttons).to_have_count(6)
    box = buttons.nth(1).bounding_box()
    assert box is not None
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

    # The two clicks of a double click, 120 ms apart, as a hand does: the second one has "detail" 2.
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.up()
    page.wait_for_timeout(120)
    page.mouse.down(click_count=2)
    page.mouse.up(click_count=2)

    page.wait_for_timeout(600)
    expect(buttons).to_have_count(5)
    assert len(_stored(data_dir).deliverables) == 5


def test_the_pages_have_no_horizontal_scroll_at_1366_by_768(
    start_app: Callable[..., str], new_page: Callable[..., Page]
) -> None:
    """RNF-9, C-UI-3: the list and the longest page of a job, with six notes and the six descriptions."""
    page = new_page()
    base = start_app(_job_with_six_deliverables_and_all_the_documents())
    for path in ("/", "/encargo/20260031"):
        page.goto(base + path)
        page.wait_for_load_state("networkidle")
        widths = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        assert widths[0] <= widths[1], f"{path}: scrollWidth {widths[0]} > clientWidth {widths[1]}"
