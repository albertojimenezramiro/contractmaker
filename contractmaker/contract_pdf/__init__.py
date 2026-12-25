"""The contract in PDF: the data of the contract of a job put into its template (ADR-0023).

The only package that imports Jinja2 and WeasyPrint.
"""

from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from weasyprint import HTML, Document
from weasyprint.urls import URLFetcher, URLFetcherResponse

from contractmaker.domain.contract import Contract
from contractmaker.domain.designer import Designer, SignatureProblem
from contractmaker.domain.formats import format_amount, format_date, format_working_days

_PACKAGE_DIR = Path(__file__).parent
_TEMPLATE = "template.html"
# The address by which the template asks for the signature of the designer, which is not a file of the package.
_SIGNATURE_URL = f"{_PACKAGE_DIR.as_uri()}/signature.png"


class _PackageFetcher(URLFetcher):
    """Reads the files of this package, the style sheet and the logo, and gives the signature of the designer: any other
    address stops the contract, and so does asking for a signature that there is not (RF-30)."""

    def __init__(self, signature: bytes | SignatureProblem) -> None:
        super().__init__(allowed_protocols=("file",), fail_on_errors=True)
        self._signature = signature

    def fetch(self, url: str, headers: dict[str, str] | None = None) -> URLFetcherResponse:
        if url == _SIGNATURE_URL:
            if isinstance(self._signature, SignatureProblem):
                raise ValueError("there is no signature for the contract")
            return URLFetcherResponse(url, self._signature, {"Content-Type": "image/png"})
        # Resolved, so that ".." or a link cannot lead out of the package.
        path = Path(url2pathname(urlsplit(url).path)).resolve()
        if not path.is_relative_to(_PACKAGE_DIR.resolve()):
            raise ValueError(f"the contract cannot read {url}")
        return super().fetch(url, headers)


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

    def layout(self, html: str) -> Document:
        """The pages of a composed contract."""
        source = HTML(
            string=html, base_url=f"{_PACKAGE_DIR.as_uri()}/", url_fetcher=_PackageFetcher(self._designer.signature)
        )
        return source.render()

    def render(self, contract: Contract) -> bytes:
        """The contract as a PDF."""
        return self.layout(self.compose(contract)).write_pdf()
