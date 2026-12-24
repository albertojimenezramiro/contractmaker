"""UI test fixtures."""

import re
from dataclasses import dataclass, field
from datetime import datetime
from html import unescape
from pathlib import Path

import pytest
from nicegui.testing import User

from contractmaker import open_jobs
from contractmaker.contract_pdf import ContractPdfRenderer
from contractmaker.domain import calculation
from contractmaker.domain.contract import Contract

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "config-sample"


@pytest.fixture(autouse=True)
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A data directory of its own for each test, set before the application starts."""
    directory = tmp_path / "data"
    directory.mkdir()
    monkeypatch.setenv("CONTRACTMAKER_DATA_DIR", str(directory))
    monkeypatch.delenv("CONTRACTMAKER_CONFIG_DIR", raising=False)
    return directory


@pytest.fixture(autouse=True)
def output_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An output directory of its own for each test, set before the application starts."""
    directory = tmp_path / "output"
    directory.mkdir()
    monkeypatch.setenv("CONTRACTMAKER_OUTPUT_DIR", str(directory))
    return directory


@pytest.fixture
def user(user: User) -> User:
    """NiceGUI's user, presented as localhost so that it goes through the real Host filter (ADR-0013)."""
    user.http_client.base_url = "http://localhost"
    return user


@dataclass
class Composed:
    """What has reached the composer of the PDF, and what it has made of it."""

    contracts: list[Contract] = field(default_factory=list)
    htmls: list[str] = field(default_factory=list)

    @property
    def contract(self) -> Contract:
        [contract] = self.contracts
        return contract

    @property
    def text(self) -> str:
        """The text of the composed contract, without its tags."""
        [html] = self.htmls
        return " ".join(unescape(re.sub(r"<[^>]*>", " ", html)).split())

    def forget(self) -> None:
        """Leave out what has been composed so far, to look at what comes next."""
        self.contracts.clear()
        self.htmls.clear()


@pytest.fixture
def composed(monkeypatch: pytest.MonkeyPatch) -> Composed:
    seen = Composed()
    compose = ContractPdfRenderer.compose

    def spy(renderer: ContractPdfRenderer, contract: Contract) -> str:
        seen.contracts.append(contract)
        seen.htmls.append(compose(renderer, contract))
        return seen.htmls[-1]

    monkeypatch.setattr(ContractPdfRenderer, "compose", spy)
    return seen


def set_clock(monkeypatch: pytest.MonkeyPatch, instant: datetime) -> None:
    """Make the tool take that instant for now when it dates a contract."""
    contract_date = calculation.contract_date
    monkeypatch.setattr(open_jobs, "contract_date", lambda _: contract_date(instant))


def change_the_rate(directory: Path, code: str, old: str, new: str) -> None:
    """Leave in the directory the sample catalog with another rate for that work order."""
    text = (SAMPLE_DIR / "catalogos.toml").read_text(encoding="utf-8")
    rate = text.index(f"tarifa = {old}", text.index(f'codigo = "{code}"'))
    text = text[:rate] + f"tarifa = {new}" + text[rate + len(f"tarifa = {old}") :]
    (directory / "catalogos.toml").write_text(text, encoding="utf-8")
