"""The output directory, where the PDF of each contract is left (ADR-0023)."""

import contextlib
import os
from pathlib import Path

from contractmaker.domain.contract import ContractNotSavedError
from contractmaker.domain.contract_number import ContractNumber


class ContractFolder:
    """Writes each contract whole: its file name never has a half written PDF."""

    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def save(self, number: ContractNumber, file_name: str, pdf: bytes, previous_file_name: str | None) -> None:
        """Leave the PDF of that job with that name, in the place of the one there was, and remove the previous PDF of
        the job if it had another name. Raises ContractNotSavedError if any step fails (RF-23)."""
        try:
            self._replace(number, file_name, pdf)
            if previous_file_name is not None and previous_file_name != file_name:
                (self._directory / previous_file_name).unlink(missing_ok=True)
        except OSError as error:
            raise ContractNotSavedError from error

    def _replace(self, number: ContractNumber, file_name: str, pdf: bytes) -> None:
        # One name per job, so a temporary left by a forced stop is overwritten the next time. Opened like any new file,
        # so it gets the usual permissions of the user; those of tempfile would only let its owner read it.
        temporary = self._directory / f".contrato-{number}.tmp"
        try:
            with temporary.open("wb") as file:
                file.write(pdf)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self._directory / file_name)
        except OSError:
            # Best effort: the error to report is the first one.
            with contextlib.suppress(OSError):
                temporary.unlink(missing_ok=True)
            raise
