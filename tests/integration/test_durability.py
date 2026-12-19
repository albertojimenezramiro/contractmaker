"""A confirmed change survives a forced stop (ADR-0016)."""

import signal
import subprocess
import sys
from datetime import date
from pathlib import Path

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import Job, JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

# Creates a job with its client, project and start date, says so and then waits to be killed without ever closing
# the database.
CHILD = """
import sys
import time
from datetime import date
from pathlib import Path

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

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

open_jobs = OpenJobs(SqliteJobRepository(Path(sys.argv[1])), clock=lambda: datetime.now(UTC))
job = open_jobs.get(ContractNumber(2026, 31))
job.set_project_name("Reforma para baño estrecho")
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
