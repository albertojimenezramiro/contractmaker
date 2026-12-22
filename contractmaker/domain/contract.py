"""What a job puts in its contract, and what is known of the PDF made with it."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class GeneratedPdf:
    """The last PDF of a job: the day it was generated and the name of its file, which always go together (RF-5)."""

    day: date
    file_name: str
