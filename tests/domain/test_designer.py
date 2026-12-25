"""What the designer's data keeps a contract from."""

import pytest

from contractmaker.domain.contract import ContractObstacle, ObstacleReason
from contractmaker.domain.designer import Designer, SignatureProblem


@pytest.mark.parametrize(
    ("problem", "reason"),
    [
        (SignatureProblem.MISSING, ObstacleReason.MISSING_SIGNATURE),
        (SignatureProblem.INVALID, ObstacleReason.INVALID_SIGNATURE),
        (SignatureProblem.TOO_LARGE, ObstacleReason.TOO_LARGE_SIGNATURE),
        (SignatureProblem.SIXTEEN_BIT_GRAYSCALE, ObstacleReason.SIXTEEN_BIT_GRAYSCALE_SIGNATURE),
    ],
)
def test_a_signature_that_cannot_be_used_keeps_the_contract_from_being_generated(
    problem: SignatureProblem, reason: ObstacleReason
) -> None:
    """RF-30: each thing that can be wrong with the signature has its own reason."""
    designer = Designer("Berta Ejemplo", "berta@example.org", "ES11", problem)

    assert designer.contract_obstacles() == (ContractObstacle(reason),)


def test_with_a_signature_nothing_of_the_designer_is_missing() -> None:
    """RF-30: the designer with a signature keeps no contract from being generated."""
    designer = Designer("Berta Ejemplo", "berta@example.org", "ES11", b"the image")

    assert designer.contract_obstacles() == ()
