"""The jobs of the reference contracts 20240024 and 20230023, with every hour of their budgets.

One source for the tests of the domain and of the interface: a typo in an hour shows up in all of them at once, and
no test passes because of the data. The hours are copied from docs/flujo actual/ejemplos/presupuestos/ and checked
against the amount of each deliverable in tests/domain/test_reference_jobs.py.
"""

from datetime import date
from decimal import Decimal

from contractmaker.domain.catalog import DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer
from contractmaker.domain.job import Job

# Any PDF, for the tests that only need a job to be locked.
SOME_PDF = GeneratedPdf(date(2027, 2, 1), "20260031 - Interiorismos García.pdf")

# A designer who lacks nothing, for the tests that build OpenJobs and do not compose a real PDF.
DESIGNER = Designer("Berta Ejemplo", "berta@example.org", "ES11", b"the image of the signature")

_RENDERING_RATE = Decimal("7.00")
_HOURLY_RATE = Decimal("22.00")
_CODES = (
    ["130-100", "130-101", "130-102"]
    + [f"140-{number}" for number in range(100, 112)]
    + ["150-100", "150-101", "150-102"]
)
# The place in the catalog is the order of the codes, which is the order of the budgets.
WORK_ORDERS = {
    code: WorkOrder(code, f"Orden {code}", _RENDERING_RATE if code == "140-110" else _HOURLY_RATE, position)
    for position, code in enumerate(_CODES, start=1)
}

# The deliverable and, for each work order with hours, its hours.
_CONTRACT_20240024 = {
    "Perspectiva frontal desde la puerta 4K": {
        "130-100": "0.1",
        "130-102": "0.2",
        "140-100": "1",
        "140-102": "0.3",
        "140-103": "0.3",
        "140-104": "0.2",
        "140-105": "0.5",
        "140-108": "0.7",
        "140-109": "0.2",
        "140-110": "8",
        "140-111": "0.5",
        "150-102": "0.7",
    },
    "Perspectiva baño 4K": {
        "140-100": "0.5",
        "140-102": "0.3",
        "140-103": "0.2",
        "140-104": "0.5",
        "140-105": "0.4",
        "140-108": "0.2",
        "140-109": "0.2",
        "140-110": "8",
        "140-111": "0.5",
    },
    "Perspectiva inodoro 4K": {
        "140-100": "0.2",
        "140-102": "0.3",
        "140-103": "0.2",
        "140-104": "0.2",
        "140-108": "0.1",
        "140-109": "0.2",
        "140-110": "8",
        "140-111": "0.5",
    },
}
_CONTRACT_20230023 = {
    "Perspectiva 4K – general salón": {
        "130-100": "0.5",
        "130-101": "0.5",
        "130-102": "0.75",
        "140-100": "2",
        "140-101": "1",
        "140-102": "0.5",
        "140-103": "1",
        "140-104": "2",
        "140-105": "0.5",
        "140-106": "0.25",
        "140-108": "1",
        "140-109": "0.25",
        "140-110": "7",
        "140-111": "0.5",
        "150-100": "1",
        "150-101": "1",
        "150-102": "2",
    },
    "Perspectiva 1080 – detalle mueble de tv": {
        "140-100": "0.25",
        "140-102": "0.2",
        "140-103": "0.2",
        "140-108": "0.2",
        "140-109": "0.5",
        "140-110": "2",
        "140-111": "0.5",
        "150-100": "0.25",
        "150-101": "0.5",
        "150-102": "0.5",
    },
}


def _job(number: int, deliverables: dict[str, dict[str, str]]) -> Job:
    job = Job(ContractNumber(2026, number))
    for name, hours in deliverables.items():
        work_orders = tuple(WORK_ORDERS[code] for code in hours)
        deliverable = job.add_deliverable(DeliverableType(name, name, work_orders))
        for code, text in hours.items():
            job.set_hours(deliverable, code, Decimal(text))
    return job


def job_20240024() -> Job:
    """The job 20260031 with the hours of the contract 20240024: 159,40 €, 117,60 € and 93,40 €."""
    return _job(31, _CONTRACT_20240024)


def job_20230023() -> Job:
    """The job 20260031 with the hours of the contract 20230023: 373,50 € and 82,20 €."""
    return _job(31, _CONTRACT_20230023)


FLOOR_PLAN = RequiredDocumentType("Plano arquitectónico ortogonal de planta", 1)
ELEVATION_PLAN = RequiredDocumentType("Plano arquitectónico ortogonal de alzado", 2)


def reference_job() -> Job:
    """The reference job of E3-H1: the 20260031 with everything its contract needs, the hours of the contract 20240024
    in three deliverables and two kinds of documentation."""
    job = job_20240024()
    job.set_client_name("Interiorismos García")
    job.set_project_name("Reforma para baño estrecho")
    job.set_start_date(date(2027, 2, 5))
    job.add_required_document(FLOOR_PLAN)
    job.add_required_document(ELEVATION_PLAN)
    return job


def job_of_no_amount() -> Job:
    """The reference job with a single deliverable, whose hours are all in a work order at 0,00 €/h."""
    job = reference_job()
    for deliverable in job.deliverables:
        job.remove_deliverable(deliverable)
    free = WorkOrder("140-107", "Sin coste", Decimal("0.00"), 11)
    added = job.add_deliverable(DeliverableType("Sin coste", "Sin coste.", (free,)))
    job.set_hours(added, free.code, Decimal(1))
    return job
