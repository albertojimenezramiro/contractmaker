"""The output directory: how the PDF of a contract is written there (ADR-0023)."""

import errno
import os
import stat
from collections.abc import Callable
from pathlib import Path

import pytest

from contractmaker.contract_folder import ContractFolder
from contractmaker.domain.contract import ContractNotSavedError
from contractmaker.domain.contract_number import ContractNumber

NUMBER = ContractNumber(2026, 31)
NAME = "20260031 - Interiorismos García.pdf"
OTHER_NAME = "20260031 - Estudio Norte.pdf"


def _files(directory: Path) -> dict[str, bytes]:
    return {each.name: each.read_bytes() for each in directory.iterdir()}


def test_the_file_is_left_whole_with_its_name_and_no_temporaries(tmp_path: Path) -> None:
    """RF-23, ADR-0023: the output directory has the PDF with all its bytes, and nothing else."""
    ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)
    assert _files(tmp_path) == {NAME: b"%PDF-new"}


def test_the_file_has_the_usual_permissions_of_the_user(tmp_path: Path) -> None:
    """RF-23: the permissions of any new file, not the private ones of a temporary file."""
    previous_mask = os.umask(0o022)
    try:
        ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)
    finally:
        os.umask(previous_mask)
    assert (tmp_path / NAME).stat().st_mode & 0o777 == 0o644


def test_it_takes_the_place_of_the_one_with_the_same_name(tmp_path: Path) -> None:
    """RF-23, ADR-0023: generating again replaces the file, and does not remove it as the previous one."""
    (tmp_path / NAME).write_bytes(b"%PDF-old")
    ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", NAME)
    assert _files(tmp_path) == {NAME: b"%PDF-new"}


def test_the_previous_one_with_another_name_is_removed(tmp_path: Path) -> None:
    """RF-23, ADR-0023: after changing the client, only the new file is left; other files stay."""
    (tmp_path / NAME).write_bytes(b"%PDF-old")
    (tmp_path / "another.pdf").write_bytes(b"%PDF-another")
    ContractFolder(tmp_path).save(NUMBER, OTHER_NAME, b"%PDF-new", NAME)
    assert _files(tmp_path) == {OTHER_NAME: b"%PDF-new", "another.pdf": b"%PDF-another"}


def test_a_previous_name_that_is_the_same_file_as_the_new_one_is_not_removed(tmp_path: Path) -> None:
    """RF-23, ADR-0023: a directory that does not tell capitals apart gives one file two names, and removing the
    previous one would remove the contract just written. A link gives the two names here."""
    previous = "20260031 - interiorismos garcía.pdf"
    (tmp_path / previous).symlink_to(NAME)
    ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", previous)
    assert (tmp_path / NAME).read_bytes() == b"%PDF-new"
    assert (tmp_path / previous).read_bytes() == b"%PDF-new"


def test_a_previous_one_that_is_no_longer_there_is_not_an_error(tmp_path: Path) -> None:
    """RF-23: the designer can have deleted or moved it."""
    ContractFolder(tmp_path).save(NUMBER, OTHER_NAME, b"%PDF-new", NAME)
    assert _files(tmp_path) == {OTHER_NAME: b"%PDF-new"}


def test_a_temporary_left_by_a_forced_stop_is_overwritten(tmp_path: Path) -> None:
    """ADR-0023: the temporary has one name per job, so a leftover does not pile up or get in the way."""
    (tmp_path / ".contrato-20260031.tmp").write_bytes(b"%PDF-half, and longer than the new one")
    ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)
    assert _files(tmp_path) == {NAME: b"%PDF-new"}


def test_the_whole_pdf_is_written_when_it_is_taken_to_disk(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """RNF-7, ADR-0023: no byte is left in the buffer of the program when the file is synced."""
    sizes = []
    real_fsync = os.fsync

    def record(descriptor: int) -> None:
        status = os.fstat(descriptor)
        if stat.S_ISREG(status.st_mode):
            sizes.append(status.st_size)
        real_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", record)
    ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)
    assert sizes == [len(b"%PDF-new")]


def test_the_directory_is_taken_to_disk_with_its_final_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """RNF-7, ADR-0016, ADR-0023: the job is saved after this, so a power cut cannot leave it locked without its PDF.
    A power cut cannot be tested: what is checked is that the directory is synced once renaming and removing are done."""
    (tmp_path / NAME).write_bytes(b"%PDF-old")
    listings = []
    real_fsync = os.fsync

    def record(descriptor: int) -> None:
        status = os.fstat(descriptor)
        if stat.S_ISDIR(status.st_mode):
            assert os.path.samestat(status, tmp_path.stat())
            listings.append(sorted(os.listdir(tmp_path)))
        real_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", record)
    ContractFolder(tmp_path).save(NUMBER, OTHER_NAME, b"%PDF-new", NAME)
    assert listings == [[OTHER_NAME]]


def _fail_on_directories(monkeypatch: pytest.MonkeyPatch, error_number: int) -> None:
    real_fsync = os.fsync

    def fsync(descriptor: int) -> None:
        if stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise OSError(error_number, os.strerror(error_number))
        real_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", fsync)


@pytest.mark.parametrize("error_number", [errno.EINVAL, errno.ENOTSUP])
def test_a_directory_that_cannot_be_synced_still_takes_the_contract(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error_number: int
) -> None:
    """RF-23, ADR-0015: some network folders do not sync directories, and the contract is generated there anyway."""
    _fail_on_directories(monkeypatch, error_number)
    ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)
    assert _files(tmp_path) == {NAME: b"%PDF-new"}


def test_a_disk_failure_syncing_the_directory_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """RF-23, RNF-7: any other error means the PDF may not be on disk, so the job must not be locked."""
    _fail_on_directories(monkeypatch, errno.EIO)
    with pytest.raises(ContractNotSavedError):
        ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)


def _fail(*_: object, **__: object) -> None:
    raise OSError("disk failure")


@pytest.mark.parametrize("step", ["fsync", "replace"])
def test_a_failure_before_the_end_leaves_the_file_as_it_was(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    """RF-23, ADR-0023: writing or replacing fails, the definitive file keeps its old bytes and no temporary stays."""
    (tmp_path / NAME).write_bytes(b"%PDF-old")
    monkeypatch.setattr(os, step, _fail)
    with pytest.raises(ContractNotSavedError) as error:
        ContractFolder(tmp_path).save(NUMBER, NAME, b"%PDF-new", None)
    assert isinstance(error.value.__cause__, OSError)
    assert _files(tmp_path) == {NAME: b"%PDF-old"}


def test_a_failure_removing_the_previous_one_is_an_error(tmp_path: Path) -> None:
    """RF-23, ADR-0023: the previous one cannot be removed (here it is a directory); the new one is already whole."""
    (tmp_path / NAME).mkdir()
    with pytest.raises(ContractNotSavedError):
        ContractFolder(tmp_path).save(NUMBER, OTHER_NAME, b"%PDF-new", NAME)
    assert (tmp_path / OTHER_NAME).read_bytes() == b"%PDF-new"


def _a_missing_directory(tmp_path: Path) -> Path:
    return tmp_path / "missing"


def _a_file_instead(tmp_path: Path) -> Path:
    directory = tmp_path / "output"
    directory.write_text("", encoding="utf-8")
    return directory


@pytest.mark.parametrize("unusable", [_a_missing_directory, _a_file_instead])
def test_a_directory_that_cannot_be_written_is_an_error(tmp_path: Path, unusable: Callable[[Path], Path]) -> None:
    """RF-23: nothing is left behind, and the error keeps the technical detail for the log. The permissions are not
    used: the tests can run as a user who writes anywhere."""
    directory = unusable(tmp_path)
    with pytest.raises(ContractNotSavedError):
        ContractFolder(directory).save(NUMBER, NAME, b"%PDF-new", None)
    assert not (directory / NAME).exists()
