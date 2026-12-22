"""The contract in PDF: the data of the contract of a job put into its template (ADR-0023).

The only package that imports Jinja2 and WeasyPrint.
"""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from contractmaker.domain.contract import Contract
from contractmaker.domain.designer import Designer
from contractmaker.domain.formats import format_amount, format_date, format_working_days

_PACKAGE_DIR = Path(__file__).parent
_TEMPLATE = "template.html"


class ContractPdfRenderer:
    """Composes the contract of a designer from the data of a job."""

    def __init__(self, designer: Designer) -> None:
        self._designer = designer
        # Escaped always, and with an error for a missing piece of data instead of a gap (RF-24).
        environment = Environment(loader=FileSystemLoader(_PACKAGE_DIR), autoescape=True, undefined=StrictUndefined)
        environment.filters.update(amount=format_amount, date=format_date, working_days=format_working_days)
        self._template = environment.get_template(_TEMPLATE)

    def compose(self, contract: Contract) -> str:
        """The contract as an HTML document."""
        return self._template.render(contract=contract, designer=self._designer)
