"""A confirmed change survives a forced stop (ADR-0016)."""

import signal
import subprocess
import sys
from datetime import date
from pathlib import Path

from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.job import JobStatus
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


def test_saved_job_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, RF-4, ADR-0016: killing the process right after creating 20260025 keeps its client, project and date."""
    with subprocess.Popen(
        [sys.executable, "-c", CHILD, str(tmp_path)], cwd=REPOSITORY_ROOT, stdout=subprocess.PIPE, text=True
    ) as child:
        assert child.stdout is not None
        line = child.stdout.readline()
        child.kill()
    assert line == "saved\n"
    assert child.returncode == -signal.SIGKILL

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
