"""The jobs of the reference contracts, which the tests of the price take as their data."""

import pytest

from contractmaker.domain.job import Job
from tests.reference_jobs import job_20230023, job_20240024


@pytest.mark.parametrize(
    ("job", "amounts"),
    [
        (job_20240024(), ["159.40", "117.60", "93.40"]),
        (job_20230023(), ["373.50", "82.20"]),
    ],
)
def test_the_reference_jobs_give_the_amount_of_each_deliverable_of_their_contract(job: Job, amounts: list[str]) -> None:
    """RF-15, RF-17: the hours copied from the budgets give the amount each contract charged for each deliverable."""
    assert [str(deliverable.amount()) for deliverable in job.deliverables] == amounts
