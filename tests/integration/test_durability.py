"""A confirmed change survives a forced stop (ADR-0014)."""

import signal
import subprocess
import sys
from pathlib import Path

from contractmaker.domain.job import JobStatus
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]

# Creates a job, changes it, says so and then waits to be killed without ever closing the database.
CHILD = """
import sys
import time
from pathlib import Path

from contractmaker.domain.job import Job
from contractmaker.persistence.sqlite_repository import SqliteJobRepository

repository = SqliteJobRepository(Path(sys.argv[1]))
job = Job(20260025, client_name="Interiorismos García")
repository.add(job)
job.set_project_name("Baño")
repository.save(job)
print("saved", flush=True)
time.sleep(60)
"""


def test_saved_job_survives_sigkill(tmp_path: Path) -> None:
    """RNF-7, ADR-0014: killing the process right after saving does not lose anything."""
    with subprocess.Popen(
        [sys.executable, "-c", CHILD, str(tmp_path)], cwd=REPOSITORY_ROOT, stdout=subprocess.PIPE, text=True
    ) as child:
        assert child.stdout is not None
        line = child.stdout.readline()
        child.kill()
    assert line == "saved\n"
    assert child.returncode == -signal.SIGKILL

    repository = SqliteJobRepository(tmp_path)
    job = repository.get(20260025)
    repository.close()
    assert (job.client_name, job.project_name, job.status) == ("Interiorismos García", "Baño", JobStatus.DRAFT)
