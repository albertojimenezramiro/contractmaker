"""The output directory, where the PDF of each contract is left (ADR-0023)."""

import contextlib
import errno
import os
from pathlib import Path

from contractmaker.domain.contract import ContractNotSavedError
from contractmaker.domain.contract_number import ContractNumber

# What a file system that cannot sync a directory answers, as some network folders do.
_SYNC_NOT_SUPPORTED = frozenset({errno.EINVAL, errno.ENOTSUP})


class ContractFolder:
    """Writes each contract whole: its file name never has a half written PDF."""

    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def save(self, number: ContractNumber, file_name: str, pdf: bytes, previous_file_name: str | None) -> None:
        """Leave the PDF of that job with that name, in the place of the one there was, and remove the previous PDF of
        the job if it had another name. Raises ContractNotSavedError if any step fails (RF-23)."""
        try:
            self._replace(number, file_name, pdf)
            if previous_file_name is not None:
                self._remove_previous(previous_file_name, file_name)
            # Last, so that the renaming and the removal are on disk before the job is saved as generated.
            self._sync_directory()
        except OSError as error:
            raise ContractNotSavedError from error

    def _remove_previous(self, previous_file_name: str, file_name: str) -> None:
        previous = self._directory / previous_file_name
        # Compared as files and not as texts: in a directory that does not tell capitals apart, two names that differ
        # only in them are one file, the one just written.
        if previous.exists() and not previous.samefile(self._directory / file_name):
            previous.unlink(missing_ok=True)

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

    def _sync_directory(self) -> None:
        descriptor = os.open(self._directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        except OSError as error:
            if error.errno not in _SYNC_NOT_SUPPORTED:
                raise
        finally:
            os.close(descriptor)
