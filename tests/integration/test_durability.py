"""A confirmed change survives a forced stop (ADR-0016)."""

import signal
import subprocess
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from tests.reference_jobs import reference_job

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

# Creates a job with its client, project and start date, says so and then waits to be killed without ever closing
# the database.
CHILD = """
import sys
import time
from datetime import date
from decimal import Decimal
from pathlib import Path

from contractmaker.domain.catalog import DeliverableType, WorkOrder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

repository = SqliteJobRepository(Path(sys.argv[1]))
repository.add(Job(ContractNumber(2026, 25), "Interiorismos García", "Reforma para baño estrecho", start_date=date(2027, 2, 5)))
print("saved", flush=True)
time.sleep(60)
"""

# Changes the project of the job 20260031, already stored, as the page of a job does: with OpenJobs. Then as above.
CHANGING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.set_project_name("Reforma para baño estrecho")
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""

# Adds a deliverable with a note to the job 20260031, already stored, as its page does: with OpenJobs.
ANNOTATING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.catalog import DeliverableType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
deliverable = job.add_deliverable(DeliverableType("Perspectiva peatonal interior", "Perspectiva interior, en *.JPG.", ()))
open_jobs.save(job)
job.set_deliverable_note(deliverable, "Vista de zona de baño")
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


# Adds a required document to the job 20260031, already stored, as its page does: with OpenJobs.
ASKING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.catalog import RequiredDocumentType
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.add_required_document(RequiredDocumentType("Plano arquitectónico ortogonal de planta.", 1))
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""

# Writes 8 hours in the work order 140-110 of the deliverable of the job 20260031, already stored, as the page of a job
# will: with OpenJobs.
HOURS_CHILD = """
import sys
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.set_hours(job.deliverables[0], "140-110", Decimal(8))
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


# Adds the work order 130-102 with 0.2 hours to the deliverable of the job 20260031, already stored, and removes its
# 140-109, as the page of a job does: with OpenJobs, saving each change.
WORK_ORDERS_CHILD = """
import sys
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.catalog import WorkOrder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
deliverable = job.deliverables[0]
job.add_work_order(deliverable, WorkOrder("130-102", "Modelado de la maqueta", Decimal("22.00"), 4))
open_jobs.save(job)
job.set_hours(deliverable, "130-102", Decimal("0.2"))
open_jobs.save(job)
job.remove_work_order(deliverable, "140-109")
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


# Generates the contract of the job 20260031, already stored and complete, as the page of a job will: with OpenJobs, the
# real composer and the output directory.
GENERATING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.contract_pdf import ContractPdfRenderer
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository
from tests.png_files import png

designer = Designer("Berta Ejemplo", "berta@example.org", "ES11", png())
renderer = ContractPdfRenderer(designer)
open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])),
    lambda: datetime(2027, 2, 1, 12, 0, tzinfo=UTC),
    renderer.render,
    ContractFolder(Path(sys.argv[1]) / "output"),
    designer,
)
open_jobs.generate_contract(open_jobs.get(ContractNumber(2026, 31)))
print("saved", flush=True)
time.sleep(60)
"""


# Marks the job 20260031, already stored, as rush, as its page does: with OpenJobs.
RUSHING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.set_rush(True)
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


# Agrees a turnaround of 3 days for the rush job 20260031, already stored, as its page will: with OpenJobs.
AGREEING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.set_agreed_turnaround_days(3)
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


# Agrees 7 revision days for the job 20260031, already stored and not rush, as its page will: with OpenJobs.
AGREEING_REVISION_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.set_agreed_revision_days(7)
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


# Puts the job 20260031, already stored with its PDF generated, back "en preparación", as its page does: with OpenJobs.
REOPENING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
open_jobs.reopen(open_jobs.get(ContractNumber(2026, 31)))
print("saved", flush=True)
time.sleep(60)
"""


# Agrees 30 €/h for the 140-100 of the job 20260031, already stored, as its page does: with OpenJobs.
RATING_CHILD = """
import sys
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(
    SqliteJobRepository(Path(sys.argv[1])), lambda: datetime.now(UTC), lambda _: b"", ContractFolder(Path(sys.argv[1])),
    Designer("Berta Ejemplo", "berta@example.org", "ES11", b""),
)
job = open_jobs.get(ContractNumber(2026, 31))
job.set_rate("140-100", Decimal(30))
open_jobs.save(job)
print("saved", flush=True)
time.sleep(60)
"""


def _kill_once_saved(script: str, data_dir: Path) -> None:
    """Run the script in a process of its own and kill it with SIGKILL as soon as it says it has saved."""
    with subprocess.Popen(
        [sys.executable, "-c", script, str(data_dir)], cwd=REPOSITORY_ROOT, stdout=subprocess.PIPE, text=True
    ) as child:
        assert child.stdout is not None
        line = child.stdout.readline()
        child.kill()
    assert line == "saved\n"
    assert child.returncode == -signal.SIGKILL


def test_saved_job_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-4, ADR-0016: killing the process right after creating 20260025 keeps its client, project and date."""
    _kill_once_saved(CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    [job] = repository.list_jobs()
    repository.close()
    assert job.contract_number == ContractNumber(2026, 25)
    assert (job.client_name, job.project_name, job.start_date, job.status) == (
        "Interiorismos García",
        "Reforma para baño estrecho",
        date(2027, 2, 5),
        JobStatus.DRAFT,
    )


def test_a_saved_change_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-4, ADR-0016: CA-9, killing the process right after changing the project of 20260031 keeps it."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(Job(ContractNumber(2026, 31), "Interiorismos García"))
    repository.close()

    _kill_once_saved(CHANGING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (job.client_name, job.project_name) == ("Interiorismos García", "Reforma para baño estrecho")


def test_a_saved_deliverable_survives_sigkill_with_its_note(tmp_path: Path) -> None:
    """RNF-7, RF-4, ADR-0016: CA-9, killing the process right after adding and annotating a deliverable of 20260031
    keeps it with its note."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(Job(ContractNumber(2026, 31), "Interiorismos García"))
    repository.close()

    _kill_once_saved(ANNOTATING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    [deliverable] = repository.get(ContractNumber(2026, 31)).deliverables
    repository.close()
    assert (deliverable.short_name, deliverable.description, deliverable.note) == (
        "Perspectiva peatonal interior",
        "Perspectiva interior, en *.JPG.",
        "Vista de zona de baño",
    )


def test_a_saved_required_document_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-4, ADR-0016: CA-8, killing the process right after adding a required document to 20260031 keeps it."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(Job(ContractNumber(2026, 31), "Interiorismos García"))
    repository.close()

    _kill_once_saved(ASKING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    [document] = repository.get(ContractNumber(2026, 31)).required_documents
    repository.close()
    assert (document.description, document.catalog_position) == ("Plano arquitectónico ortogonal de planta.", 1)


def test_saved_hours_survive_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-14, ADR-0016: CA-12, killing the process right after writing 8 hours in the 140-110 of a deliverable of
    20260031 keeps them, and the rest of its work orders without hours."""
    rendering = WorkOrder("140-110", "Render – Renderizado", Decimal("7.00"), 11)
    modeling = WorkOrder("140-108", "Modelado – Edificación", Decimal("22.50"), 9)
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    job.add_deliverable(
        DeliverableType("Perspectiva peatonal interior", "Perspectiva interior.", (modeling, rendering))
    )
    repository = SqliteJobRepository(tmp_path)
    repository.add(job)
    repository.close()

    _kill_once_saved(HOURS_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    [deliverable] = repository.get(ContractNumber(2026, 31)).deliverables
    repository.close()
    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [
        ("140-108", Decimal(0)),
        ("140-110", Decimal(8)),
    ]


def test_added_and_removed_work_orders_survive_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-14, RF-42, ADR-0016: CA-10 of E2-H2, killing the process right after adding the 130-102 with 0,2 hours
    and removing the 140-109 keeps both changes."""
    modeling = WorkOrder("140-109", "Modelado – Mobiliario", Decimal("22.00"), 20)
    rendering = WorkOrder("140-110", "Render – Renderizado", Decimal("7.00"), 21)
    job = Job(ContractNumber(2026, 31), "Interiorismos García")
    job.add_deliverable(
        DeliverableType("Perspectiva peatonal interior", "Perspectiva interior.", (modeling, rendering))
    )
    repository = SqliteJobRepository(tmp_path)
    repository.add(job)
    repository.close()

    _kill_once_saved(WORK_ORDERS_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    [deliverable] = repository.get(ContractNumber(2026, 31)).deliverables
    repository.close()
    assert [(line.work_order.code, line.hours) for line in deliverable.estimate_lines] == [
        ("130-102", Decimal("0.2")),
        ("140-110", Decimal(0)),
    ]


def test_a_generated_contract_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-5, RF-23, ADR-0023: killing the process right after generating the contract of 20260031 keeps its
    status, the date of the PDF and the name of its file, and the PDF is whole in the output directory."""
    (tmp_path / "output").mkdir()
    repository = SqliteJobRepository(tmp_path)
    repository.add(reference_job())
    repository.close()

    _kill_once_saved(GENERATING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    name = "20260031 - Interiorismos García.pdf"
    assert (job.status, job.last_pdf) == (JobStatus.PDF_GENERATED, GeneratedPdf(date(2027, 2, 1), name))
    [pdf] = (tmp_path / "output").iterdir()
    assert pdf.name == name
    content = pdf.read_bytes()
    assert content.startswith(b"%PDF-")
    assert content.rstrip().endswith(b"%%EOF")


def test_a_saved_rush_mark_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-13, ADR-0016: CA-11, killing the process right after marking 20260031 as rush keeps the mark, and its
    total is 672,28 €."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(reference_job())
    repository.close()

    _kill_once_saved(RUSHING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (job.is_rush, job.total()) == (True, Decimal("672.28"))


def test_a_saved_agreed_turnaround_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-38, ADR-0016: CA-11 of E4-H3, killing the process right after agreeing 3 days for the rush job 20260031
    keeps them, and its turnaround is 3 days."""
    job = reference_job()
    job.set_rush(True)
    repository = SqliteJobRepository(tmp_path)
    repository.add(job)
    repository.close()

    _kill_once_saved(AGREEING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (job.is_rush, job.agreed_turnaround_days, job.turnaround_days()) == (True, 3, 3)


def test_saved_agreed_revision_days_survive_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-20, ADR-0016: killing the process right after agreeing 7 revision days for 20260031, which is not rush,
    keeps them."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(reference_job())
    repository.close()

    _kill_once_saved(AGREEING_REVISION_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (job.is_rush, job.agreed_revision_days, job.revision_days()) == (False, 7, 7)


def test_a_reopened_job_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-40: CA-4, killing the process right after putting 20260031 back "en preparación" keeps it so, with the
    date and the name of its last PDF."""
    pdf = GeneratedPdf(date(2027, 2, 1), "20260031 - Interiorismos García.pdf")
    job = reference_job()
    job.mark_pdf_generated(pdf)
    repository = SqliteJobRepository(tmp_path)
    repository.add(job)
    repository.close()

    _kill_once_saved(REOPENING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    assert (job.status, job.last_pdf) == (JobStatus.DRAFT, pdf)


def test_an_agreed_rate_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-16, ADR-0016: CA-13 of E6-H1, killing the process right after agreeing 30 €/h for the 140-100 of
    20260031 keeps it in its three deliverables, and its total is 464,64 €."""
    repository = SqliteJobRepository(tmp_path)
    repository.add(reference_job())
    repository.close()

    _kill_once_saved(RATING_CHILD, tmp_path)

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(ContractNumber(2026, 31))
    repository.close()
    rates = [
        line.work_order.rate
        for deliverable in job.deliverables
        for line in deliverable.estimate_lines
        if line.work_order.code == "140-100"
    ]
    assert (rates, job.total()) == ([Decimal(30)] * 3, Decimal("464.64"))
