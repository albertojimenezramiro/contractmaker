"""The person who prepares the offers and signs the contracts."""

from dataclasses import dataclass
from enum import Enum, auto

from contractmaker.domain.contract import ContractObstacle, ObstacleReason


class SignatureProblem(Enum):
    """Why there is no signature that the PDF can have (RF-30)."""

    MISSING = auto()
    INVALID = auto()
    TOO_LARGE = auto()
    SIXTEEN_BIT_GRAYSCALE = auto()


_REASONS = {
    SignatureProblem.MISSING: ObstacleReason.MISSING_SIGNATURE,
    SignatureProblem.INVALID: ObstacleReason.INVALID_SIGNATURE,
    SignatureProblem.TOO_LARGE: ObstacleReason.TOO_LARGE_SIGNATURE,
    SignatureProblem.SIXTEEN_BIT_GRAYSCALE: ObstacleReason.SIXTEEN_BIT_GRAYSCALE_SIGNATURE,
}


@dataclass(frozen=True)
class Designer:
    name: str
    email: str
    iban: str
    # The PNG image of the signature, or what is wrong with it: then no PDF can be generated (RF-30).
    signature: bytes | SignatureProblem

    def contract_obstacles(self) -> tuple[ContractObstacle, ...]:
        """What the designer lacks to generate a contract."""
        if isinstance(self.signature, SignatureProblem):
            return (ContractObstacle(_REASONS[self.signature]),)
        return ()
