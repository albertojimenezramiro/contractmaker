"""State catalog: every component in each of its states, with fixed data and the theme (ADR-0017).

A development program, apart from the tool: main.py never imports it and the production image does not contain it.
Run it with ./components.sh and open http://localhost:8081. Each state is declared once, in CATALOG.
"""

import unicodedata
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

from nicegui import background_tasks, ui

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.calculation import NOT_WHOLE_DAYS
from contractmaker.domain.catalog import Catalog, Category, DeliverableType, RequiredDocumentType, WorkOrder
from contractmaker.domain.contract import GeneratedPdf
from contractmaker.domain.contract_number import ContractNumber
from contractmaker.domain.designer import Designer, SignatureProblem
from contractmaker.domain.formats import InvalidDateError, InvalidHoursError, InvalidRateError
from contractmaker.domain.job import Deliverable, EstimateLine, Job, JobNotSavedError, JobStatus, RequiredDocument
from contractmaker.open_jobs import OpenJobs
from contractmaker.persistence.memory_repository import InMemoryJobRepository
from contractmaker.ui.agreed_days import REVISION_DAYS, TURNAROUND, AgreedDays, AgreedDaysField
from contractmaker.ui.base import (
    Amount,
    ConfirmDialog,
    DateField,
    DaysField,
    EmptyState,
    HoursField,
    Notice,
    PageHeader,
    RateField,
    StatusBadge,
)
from contractmaker.ui.contract_generation import ContractGeneration
from contractmaker.ui.deliverable_list import REMOVAL_QUESTION, DeliverableList
from contractmaker.ui.deliverable_picker import DeliverablePicker
from contractmaker.ui.error_page import ErrorPage
from contractmaker.ui.estimate import DeliverableEstimate, WorkOrderPicker
from contractmaker.ui.home_page import DEMO_MODE_NOTICE, HomePage
from contractmaker.ui.job_amounts import JobAmounts
from contractmaker.ui.job_data_form import JobDataForm
from contractmaker.ui.job_deadlines import JobDeadlines
from contractmaker.ui.job_list import JobList
from contractmaker.ui.job_page import JobPage
from contractmaker.ui.job_saver import JobSaver
from contractmaker.ui.new_job_form import NewJobForm
from contractmaker.ui.pdf_generated_notice import PdfGeneratedNotice
from contractmaker.ui.required_document_list import RequiredDocumentList
from contractmaker.ui.rush_mark import RushMark
from contractmaker.ui.theme import apply_theme

PORT = 8081
FIXED_DATA_NOTICE = "Datos fijos de ejemplo: no son los encargos del diseñador."
LONG_CLIENT_NAME = (
    "Estudio de Arquitectura e Interiorismos García, Martínez y Asociados para la Rehabilitación de Viviendas"
)


# Nothing is composed with it: it is only there so that nothing of the designer is missing.
_DESIGNER = Designer("Alex Ejemplo García", "alex.ejemplo@example.com", "ES00 0000 0000 0000 0000 0000", b"signature")


def _open_jobs_on(repository: InMemoryJobRepository, designer: Designer = _DESIGNER) -> OpenJobs:
    """No state of the catalog leaves a contract: it composes an empty PDF for a directory that does not exist, which is
    also how the state of a contract that cannot be saved is reached."""
    return OpenJobs(
        repository, _fixed_clock, lambda contract: b"", ContractFolder(Path("no-output-in-the-catalog")), designer
    )


def _open_jobs(*jobs: Job) -> OpenJobs:
    """A fresh in-memory repository for each page, so that what is created in one state stays there."""
    repository = InMemoryJobRepository()
    for job in jobs:
        repository.add(job)
    return _open_jobs_on(repository)


def _fixed_clock() -> datetime:
    return datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def _sample_jobs() -> list[Job]:
    return [
        Job(ContractNumber(2026, 25), "Interiorismos García", "Reforma para baño estrecho"),
        Job(
            ContractNumber(2026, 26),
            "Óscar Armendía Pérez",
            "Vivienda unifamiliar",
            JobStatus.PDF_GENERATED,
            last_pdf=GeneratedPdf(date(2026, 12, 10), "20260026 - Óscar Armendía Pérez.pdf"),
        ),
        Job(ContractNumber(2026, 27)),
    ]


# 150 characters, the longest project the list is expected to show whole (CA-8 of E1-H2).
LONG_PROJECT_NAME = (
    "Rehabilitación integral de una vivienda unifamiliar entre medianeras con ampliación del ático, "
    "nueva cocina abierta al comedor y dos baños reformados."
)
NOT_SAVED = "No se ha podido guardar el encargo. Comprueba que se puede escribir en el directorio de datos."
LONG_NOTICE = (
    "Faltan datos para generar el PDF: el nombre del cliente, la fecha de comienzo, al menos un entregable con horas "
    "y la tarifa de cada orden de trabajo. Complétalos en las secciones de arriba y vuelve a pulsar el botón."
)


LONG_EMPTY_STATE = (
    "Este encargo aún no tiene documentación requerida. Añade desde el catálogo cada documento que el cliente tiene que "
    "entregar antes de la fecha de comienzo: planos, fotografías del estado actual, referencias y materiales."
)


# Work orders as in the sample catalog. The third one has the longest description of it (70 characters).
WORK_ORDERS = (
    WorkOrder("140-100", "Render - Dirección creativa", Decimal("22.00"), 11),
    WorkOrder("140-103", "Render – Configuración de iluminación", Decimal("22.00"), 14),
    WorkOrder(
        "140-104", "Render – Búsqueda y ubicación de mobiliario/sanitarios imprescindibles", Decimal("22.00"), 15
    ),
    WorkOrder("140-107", "Render – Adquisición de mapas o texturas", Decimal("0.00"), 18),
    WorkOrder("140-110", "Render – Renderizado", Decimal("7.00"), 21),
)
# Two categories of the sample catalog, with the work orders above and one of another category.
CATEGORIES = (
    Category(
        "130",
        "Modelado arquitectónico e interiorismo",
        (WorkOrder("130-102", "Modelado arquitectónico – Modelado ortogonal", Decimal("22.00"), 9),),
    ),
    Category("140", "Imagen estática, render", WORK_ORDERS),
)
# The hours of each one, in the same order: 0,5 h, 0,2 h, no hours, no hours and 8 h.
HOURS = (Decimal("0.5"), Decimal("0.2"), Decimal(0), Decimal(0), Decimal(8))


def _deliverable_type(short_name: str, default_work_orders: tuple[WorkOrder, ...] = WORK_ORDERS) -> DeliverableType:
    description = (
        f"{short_name} a una resolución de 2160 px de alto y una relación de aspecto a decidir con el cliente, "
        "que se entregará en soporte digital mediante un fichero *.JPG."
    )
    return DeliverableType(short_name, description, default_work_orders)


def _deliverable(deliverable_type: DeliverableType, note: str = "", *, with_hours: bool = False) -> Deliverable:
    """A deliverable with the work orders of its type, with hours in them or without."""
    lines = [
        EstimateLine(work_order, hours if with_hours else Decimal(0))
        for work_order, hours in zip(deliverable_type.default_work_orders, HOURS, strict=False)
    ]
    return Deliverable(deliverable_type.short_name, deliverable_type.description, note, lines)


INTERIOR = _deliverable_type("Perspectiva peatonal interior")
# The longest short name of the sample catalog. Its deliverable in the sample job has no work orders: it was added
# before they existed.
INTERIOR_AT_NIGHT = _deliverable_type("Perspectiva peatonal interior con iluminación artificial nocturna")
# 140 characters, the most a note can have (RF-10).
LONG_NOTE = (
    "Vista desde la puerta del salón hacia la terraza, con el sofá en primer plano, la chimenea encendida "
    "y la cocina abierta al fondo, sin gente"
)
DELIVERABLE_TYPES = (_deliverable_type("Perspectiva peatonal exterior"), INTERIOR, INTERIOR_AT_NIGHT)
# The first one is the longest description of the sample catalog (CA-7 of E1-H5).
DOCUMENT_TYPES = (
    RequiredDocumentType(
        "Plano arquitectónico ortogonal de planta a escala conocida con todos los elementos constructivos del espacio "
        "a representar, preferentemente. En su defecto, esquema de planta con todas las acotaciones y medidas "
        "necesarias para representar el espacio",
        1,
    ),
    RequiredDocumentType(
        "Detalle de forma, medidas, materiales y colores de elementos de fontanería, sanitarios y grifería", 4
    ),
    RequiredDocumentType("Esquemas acotados con las medidas, forma, materiales y colores de puertas y ventanas", 6),
)
# A document asked for when the catalog still had it.
REMOVED_DOCUMENT = RequiredDocument("Fotografías del estado actual del espacio desde cada una de sus esquinas", 2)
CATALOG_OF_TYPES = Catalog(
    categories=CATEGORIES, deliverable_types=DELIVERABLE_TYPES, required_document_types=DOCUMENT_TYPES
)


def _job_with_data() -> Job:
    return Job(
        ContractNumber(2026, 25),
        "Interiorismos García",
        "Reforma para baño estrecho",
        start_date=date(2027, 2, 5),
        deliverables=[
            _deliverable(INTERIOR, "Vista de zona de baño", with_hours=True),
            _deliverable(INTERIOR),
            Deliverable(INTERIOR_AT_NIGHT.short_name, INTERIOR_AT_NIGHT.description, LONG_NOTE),
        ],
        required_documents=[RequiredDocument(each.description, each.position) for each in DOCUMENT_TYPES[::2]],
    )


def _job_with_the_amounts_of_the_contract_20240024() -> Job:
    """A job with a subtotal of 370,40 €, that of the contract 20240024: 9,2 h at 22 €/h and 24 h at 7 €/h."""
    creative, rendering = WORK_ORDERS[0], WORK_ORDERS[-1]
    lines = [EstimateLine(creative, Decimal("9.2")), EstimateLine(rendering, Decimal(24))]
    deliverable = Deliverable(INTERIOR.short_name, INTERIOR.description, estimate_lines=lines)
    return Job(ContractNumber(2026, 25), deliverables=[deliverable])


def _rush(job: Job) -> Job:
    job.set_rush(True)
    return job


def _complete_job() -> Job:
    """A job with everything its contract needs."""
    job = _job_with_the_amounts_of_the_contract_20240024()
    job.set_client_name("Interiorismos García")
    job.set_project_name("Reforma para baño estrecho")
    job.set_start_date(date(2027, 2, 5))
    job.add_required_document(DOCUMENT_TYPES[0])
    return job


def _locked_job() -> Job:
    """The job with data, with its PDF generated."""
    job = _job_with_data()
    job.mark_pdf_generated(GeneratedPdf(date(2026, 12, 10), "20260025 - Interiorismos García.pdf"))
    return job


def _contract_generation(job: Job | None = None, designer: Designer = _DESIGNER) -> ContractGeneration:
    job = job or _complete_job()
    repository = InMemoryJobRepository()
    repository.add(job)
    open_jobs = _open_jobs_on(repository, designer)
    # Nothing is generated in the catalog and there is no other window, so there is nothing to draw again.
    return ContractGeneration(
        open_jobs, job, JobSaver(open_jobs, job), on_generated=lambda: None, on_behind=lambda: None
    )


def _contract_generation_not_ready() -> None:
    # A job without documentation and with a deliverable without hours, so that the notice says several things.
    deliverable = _deliverable(INTERIOR, "Vista de zona de baño")
    _contract_generation(Job(ContractNumber(2026, 25), deliverables=[deliverable])).generate()


def _contract_generation_without_signature() -> None:
    designer = Designer(_DESIGNER.name, _DESIGNER.email, _DESIGNER.iban, SignatureProblem.MISSING)
    _contract_generation(designer=designer).generate()


def _contract_generation_not_saved() -> None:
    generation = _contract_generation()
    # What the button does; the catalog has no one to press it.
    generation.generate()


def _contract_generation_changed_elsewhere() -> None:
    # What the page does after drawing itself again; the catalog has no other window.
    _contract_generation().show_changed_elsewhere()


def _pdf_generated_notice(open_jobs: OpenJobs) -> PdfGeneratedNotice:
    # There is no page to draw again in the catalog.
    return PdfGeneratedNotice(open_jobs, _locked_job(), on_reopened=lambda: None)


def _pdf_generated_notice_not_saved() -> None:
    # What the button does; the catalog has no one to press it.
    _pdf_generated_notice(_open_jobs_on(_RefusingRepository())).reopen()


def _job_data_form(job: Job) -> JobDataForm:
    return JobDataForm(job, JobSaver(_open_jobs(job), job))


def _date_field(text: str = "", error: str | None = None, *, read_only: bool = False) -> None:
    field = DateField("Fecha de comienzo", read_only=read_only)
    field.text = text
    if error is not None:
        field.show_error(error)


def _hours_field(text: str = "", error: str | None = None, *, read_only: bool = False) -> None:
    field = HoursField(read_only=read_only)
    field.text = text
    if error is not None:
        field.show_error(error)


def _rate_field(text: str, error: str | None = None, *, read_only: bool = False) -> None:
    field = RateField(read_only=read_only)
    field.text = text
    if error is not None:
        field.show_error(error)


def _days_field(text: str = "", error: str | None = None, *, read_only: bool = False) -> None:
    field = DaysField("Plazo acordado (días laborables)", read_only=read_only)
    field.text = text
    if error is not None:
        field.show_error(error)


def _confirm_dialog() -> None:
    # Nobody answers it: the state is the dialog open, waiting.
    background_tasks.create(ConfirmDialog(REMOVAL_QUESTION.format(name=INTERIOR.short_name), "Quitar").ask())


class _RefusingRepository(InMemoryJobRepository):
    """A data directory where nothing can be written."""

    def add(self, job: Job) -> None:
        raise JobNotSavedError

    def save(self, job: Job) -> None:
        raise JobNotSavedError


def _deliverable_estimate(deliverable: Deliverable, *, locked: bool = False) -> None:
    job = Job(ContractNumber(2026, 25), deliverables=[deliverable])
    if locked:
        job.mark_pdf_generated(GeneratedPdf(date(2026, 12, 10), "20260025.pdf"))
    # Nothing is removed from the catalog: a removed deliverable would have no one to take its row away.
    saver = JobSaver(_open_jobs(job), job)
    # With a single deliverable, what may have changed is only this grid.
    estimate = DeliverableEstimate(job, deliverable, saver, CATEGORIES, on_job_changed=lambda: estimate.refresh())


def _deliverable_picker() -> DeliverablePicker:
    return DeliverablePicker(DELIVERABLE_TYPES, on_add=lambda deliverable_type: None)


def _deliverable_list(job: Job) -> None:
    DeliverableList(job, JobSaver(_open_jobs(job), job), CATEGORIES)


def _required_document_list(*documents: RequiredDocument, locked: bool = False) -> None:
    job = Job(ContractNumber(2026, 25), required_documents=documents)
    if locked:
        job.mark_pdf_generated(GeneratedPdf(date(2026, 12, 10), "20260025.pdf"))
    RequiredDocumentList(job, DOCUMENT_TYPES, JobSaver(_open_jobs(job), job))


def _rush_mark(job: Job) -> None:
    RushMark(job, JobSaver(_open_jobs(job), job))


def _job_deadlines(job: Job) -> None:
    JobDeadlines(job, JobSaver(_open_jobs(job), job))


def _rush_with_agreed_turnaround() -> Job:
    job = _rush(_job_with_the_amounts_of_the_contract_20240024())
    job.set_agreed_turnaround_days(3)
    return job


def _agreed_days(term: AgreedDays, job: Job) -> AgreedDaysField:
    return AgreedDaysField(term, JobSaver(_open_jobs(job), job))


def _agreed_days_not_valid(term: AgreedDays, job: Job) -> None:
    field = _agreed_days(term, job)
    # What the designer would write in the field and leaving it; the catalog has no one to type it.
    field._field.text = "2,5"
    field._leave()


def _locked_rush_with_agreed_turnaround() -> Job:
    job = _rush_with_agreed_turnaround()
    job.mark_pdf_generated(GeneratedPdf(date(2026, 12, 10), "20260025.pdf"))
    return job


def _with_agreed_revision_days() -> Job:
    job = _job_with_the_amounts_of_the_contract_20240024()
    job.set_agreed_revision_days(7)
    return job


def _locked_with_agreed_revision_days() -> Job:
    job = _with_agreed_revision_days()
    job.mark_pdf_generated(GeneratedPdf(date(2026, 12, 10), "20260025.pdf"))
    return job


def _job_page(number: str, *jobs: Job) -> None:
    JobPage(_open_jobs(*jobs), CATALOG_OF_TYPES, number)


def _job_saver_not_saved() -> None:
    saver = JobSaver(_open_jobs_on(_RefusingRepository()), _job_with_data())
    # What a component does after a change; the catalog has no one to make it.
    saver.save()


def _job_data_form_with_a_wrong_date() -> None:
    form = _job_data_form(_job_with_data())
    # What the designer would write in the field; the catalog has no one to type it.
    form._start_date.text = "31/02/2027"
    form._commit_start_date()


def _new_job_form_not_saved() -> None:
    form = NewJobForm(_open_jobs_on(_RefusingRepository()), on_created=lambda number: None)
    # What the designer would write in the field; the catalog has no one to type it.
    form._client_name.value = "Interiorismos García"
    form.create()


def _new_job_form_with_a_wrong_date() -> None:
    form = NewJobForm(_open_jobs(), on_created=lambda number: None)
    # What the designer would write in the field; the catalog has no one to type it.
    form._start_date.text = "31/02/2027"
    form.create()


def _work_order_picker() -> WorkOrderPicker:
    # The first two are already in the deliverable, so they cannot be chosen.
    return WorkOrderPicker(CATEGORIES, on_add=lambda work_order: None, taken=[each.code for each in WORK_ORDERS[:2]])


CATALOG: dict[str, dict[str, Callable[[], None]]] = {
    "DateField": {
        "vacía": lambda: _date_field(),
        "con fecha": lambda: _date_field("05/02/2027"),
        "no válida": lambda: _date_field("31/02/2027", str(InvalidDateError())),
        "solo lectura": lambda: _date_field("05/02/2027", read_only=True),
    },
    "HoursField": {
        "vacías": lambda: _hours_field(),
        "con horas": lambda: _hours_field("0,7"),
        "no válidas": lambda: _hours_field("0.5", str(InvalidHoursError())),
        "solo lectura": lambda: _hours_field("0,7", read_only=True),
    },
    "RateField": {
        "con tarifa": lambda: _rate_field("22,00"),
        "no válida": lambda: _rate_field("22.5", str(InvalidRateError())),
        "solo lectura": lambda: _rate_field("22,00", read_only=True),
    },
    "DaysField": {
        "vacío": lambda: _days_field(),
        "con días": lambda: _days_field("3"),
        "no válido": lambda: _days_field("2,5", NOT_WHOLE_DAYS),
        "solo lectura": lambda: _days_field("3", read_only=True),
    },
    "ConfirmDialog": {
        "abierto": _confirm_dialog,
    },
    "Notice": {
        "negative": lambda: Notice(NOT_SAVED, "negative"),
        "warning": lambda: Notice(DEMO_MODE_NOTICE, "warning"),
        "positive": lambda: Notice("Todos los datos del contrato están completos.", "positive"),
        "texto largo": lambda: Notice(LONG_NOTICE, "warning"),
        # Nothing to do in the catalog: the state is the strip with its button.
        "con botón": lambda: Notice(NOT_SAVED, "warning", button="Reintentar", on_click=lambda: None),
    },
    "Amount": {
        "cero": lambda: Amount(Decimal("0.00")),
        "con miles": lambda: Amount(Decimal("1234.56")),
        "negrita": lambda: Amount(Decimal("1234.56"), bold=True),
    },
    "EmptyState": {
        "texto corto": lambda: EmptyState("Este encargo aún no tiene entregables."),
        "texto largo": lambda: EmptyState(LONG_EMPTY_STATE),
    },
    "StatusBadge": {
        "en preparación": lambda: StatusBadge(JobStatus.DRAFT),
        "PDF generado": lambda: StatusBadge(JobStatus.PDF_GENERATED),
    },
    "PageHeader": {
        "con enlace de vuelta": lambda: PageHeader("Encargo 20260025", back=True),
        "sin enlace de vuelta": lambda: PageHeader("ContractMaker"),
    },
    "ErrorPage": {
        "dirección que no existe": ErrorPage,
        "página que falla": lambda: ErrorPage(failed=True),
    },
    "HomePage": {
        "normal": lambda: HomePage(_open_jobs(*_sample_jobs()), demo_mode=False),
        "modo de demostración": lambda: HomePage(_open_jobs(*_sample_jobs()), demo_mode=True),
    },
    "NewJobForm": {
        "vacío": lambda: NewJobForm(_open_jobs(), on_created=lambda number: None),
        "fecha no válida": _new_job_form_with_a_wrong_date,
        "no guardado": _new_job_form_not_saved,
    },
    "JobList": {
        "sin encargos": lambda: JobList(_open_jobs()),
        "con encargos": lambda: JobList(_open_jobs(*_sample_jobs())),
        "nombre largo": lambda: JobList(_open_jobs(Job(ContractNumber(2026, 25), LONG_CLIENT_NAME, LONG_PROJECT_NAME))),
    },
    "JobPage": {
        "con datos": lambda: _job_page("20260025", _job_with_data()),
        "sin datos": lambda: _job_page("20260027", Job(ContractNumber(2026, 27))),
        "encargo que no existe": lambda: _job_page("20269999"),
        "con PDF generado": lambda: _job_page("20260025", _locked_job()),
    },
    "RushMark": {
        "sin marcar": lambda: _rush_mark(_job_with_data()),
        "marcado": lambda: _rush_mark(_rush(_job_with_data())),
        "solo lectura": lambda: _rush_mark(_locked_job()),
    },
    "JobAmounts": {
        "sin horas": lambda: JobAmounts(Job(ContractNumber(2026, 27))),
        "con importes": lambda: JobAmounts(_job_with_the_amounts_of_the_contract_20240024()),
        "urgente": lambda: JobAmounts(_rush(_job_with_the_amounts_of_the_contract_20240024())),
        "urgente sin horas": lambda: JobAmounts(_rush(Job(ContractNumber(2026, 27)))),
    },
    "JobDeadlines": {
        "sin horas": lambda: _job_deadlines(Job(ContractNumber(2026, 27))),
        "con horas": lambda: _job_deadlines(_job_with_the_amounts_of_the_contract_20240024()),
        "urgente": lambda: _job_deadlines(_rush_with_agreed_turnaround()),
    },
    "AgreedDaysField": {
        "sin plazo acordado": lambda: _agreed_days(TURNAROUND, _rush(_job_with_the_amounts_of_the_contract_20240024())),
        "con plazo acordado": lambda: _agreed_days(TURNAROUND, _rush_with_agreed_turnaround()),
        "no válido": lambda: _agreed_days_not_valid(
            TURNAROUND, _rush(_job_with_the_amounts_of_the_contract_20240024())
        ),
        "solo lectura": lambda: _agreed_days(TURNAROUND, _locked_rush_with_agreed_turnaround()),
        "de cambios": lambda: _agreed_days(REVISION_DAYS, _job_with_the_amounts_of_the_contract_20240024()),
        "de cambios acordado": lambda: _agreed_days(REVISION_DAYS, _with_agreed_revision_days()),
        "de cambios no válido": lambda: _agreed_days_not_valid(
            REVISION_DAYS, _job_with_the_amounts_of_the_contract_20240024()
        ),
        "de cambios solo lectura": lambda: _agreed_days(REVISION_DAYS, _locked_with_agreed_revision_days()),
    },
    "JobDataForm": {
        "con datos": lambda: _job_data_form(_job_with_data()),
        "vacío": lambda: _job_data_form(Job(ContractNumber(2026, 27))),
        "fecha no válida": _job_data_form_with_a_wrong_date,
        "solo lectura": lambda: _job_data_form(_locked_job()),
    },
    "DeliverableList": {
        "sin entregables": lambda: _deliverable_list(Job(ContractNumber(2026, 27))),
        "con entregables": lambda: _deliverable_list(_job_with_data()),
        "solo lectura": lambda: _deliverable_list(_locked_job()),
    },
    "DeliverableEstimate": {
        "con horas": lambda: _deliverable_estimate(_deliverable(INTERIOR, with_hours=True)),
        "sin horas": lambda: _deliverable_estimate(_deliverable(INTERIOR)),
        "sin órdenes": lambda: _deliverable_estimate(Deliverable(INTERIOR.short_name, INTERIOR.description)),
        "solo lectura": lambda: _deliverable_estimate(_deliverable(INTERIOR, with_hours=True), locked=True),
    },
    "WorkOrderPicker": {
        "sin elegir": lambda: _work_order_picker(),
        "orden elegida": lambda: _work_order_picker().choose("130-102"),
    },
    "DeliverablePicker": {
        "sin elegir": lambda: _deliverable_picker(),
        "tipo elegido": lambda: _deliverable_picker().choose(INTERIOR_AT_NIGHT.short_name),
    },
    "RequiredDocumentList": {
        "sin documentación": lambda: _required_document_list(),
        "con documentación": lambda: _required_document_list(*_job_with_data().required_documents),
        "documento que ya no está en el catálogo": lambda: _required_document_list(REMOVED_DOCUMENT),
        "solo lectura": lambda: _required_document_list(*_job_with_data().required_documents, locked=True),
    },
    "ContractGeneration": {
        "lista para generar": _contract_generation,
        "falta algo": _contract_generation_not_ready,
        "falta la firma": _contract_generation_without_signature,
        "no se ha podido guardar": _contract_generation_not_saved,
        "cambiado en otra ventana": _contract_generation_changed_elsewhere,
    },
    "PdfGeneratedNotice": {
        "con PDF generado": lambda: _pdf_generated_notice(_open_jobs()),
        "no se ha podido guardar": _pdf_generated_notice_not_saved,
    },
    "JobSaver": {
        "no guardado": _job_saver_not_saved,
    },
}


def slug(text: str) -> str:
    """The text as a path segment: lower case, without accents, with hyphens for spaces."""
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return without_accents.lower().replace(" ", "-")


def state_path(component: str, state: str) -> str:
    return f"/{slug(component)}/{slug(state)}"


def _index() -> None:
    with ui.column().classes("gap-4"):
        ui.label("Catálogo de estados").classes("text-h5")
        ui.label(FIXED_DATA_NOTICE).classes("text-muted")
        for component, states in CATALOG.items():
            ui.label(component).classes("text-h6")
            for state in states:
                ui.link(f"{component} · {state}", state_path(component, state))


def _state_page(component: str, state: str, render: Callable[[], None]) -> Callable[[], None]:
    def page() -> None:
        with ui.column().classes("gap-4"):
            ui.link("← Catálogo", "/")
            ui.label(f"{component} · {state}").classes("text-h5")
            render()

    return page


def register_pages() -> None:
    ui.page("/")(_index)
    for component, states in CATALOG.items():
        for state, render in states.items():
            ui.page(state_path(component, state))(_state_page(component, state, render))


apply_theme()
register_pages()

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(host="0.0.0.0", port=PORT, reload=False, show=False, title="Catálogo de estados", language="es")
