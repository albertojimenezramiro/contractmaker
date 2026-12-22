"""What a job puts in its contract, and what is known of the PDF made with it."""

from dataclasses import dataclass
from datetime import date

from contractmaker.domain.contract_number import ContractNumber

# The most a file name takes in the usual file systems, in bytes of UTF-8 and not in characters.
_FILE_NAME_MAX_BYTES = 255
# The characters that some computer does not accept in a file name.
_NOT_IN_FILE_NAMES = str.maketrans(dict.fromkeys('/\\:*?"<>|', "-"))


def contract_file_name(number: ContractNumber, client_name: str) -> str:
    """The name of the file of a contract, "<number> - <client>.pdf", with the client cleaned and, if the name does not
    fit, cut at its end (RF-23)."""
    start, extension = f"{number} - ", ".pdf"
    room = _FILE_NAME_MAX_BYTES - len((start + extension).encode())
    # "ignore" drops the bytes of a character that the cut has left unfinished.
    client = client_name.translate(_NOT_IN_FILE_NAMES).encode()[:room].decode(errors="ignore")
    return f"{start}{client}{extension}"


@dataclass(frozen=True)
class GeneratedPdf:
    """The last PDF of a job: the day it was generated and the name of its file, which always go together (RF-5)."""

    day: date
    file_name: str
