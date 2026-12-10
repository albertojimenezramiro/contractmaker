"""The person who prepares the offers and signs the contracts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Designer:
    name: str
    email: str
    iban: str
    # The PNG image of the signature, or None if there is none: then no PDF can be generated (RF-30).
    signature: bytes | None
