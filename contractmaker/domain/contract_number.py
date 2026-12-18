"""The contract number of a job: its year and a sequence that continues across years (RF-2)."""

from dataclasses import dataclass
from typing import Self

FIRST_SEQUENCE_NUMBER = 25
_DIGITS_OF_EACH_PART = 4
# What the year is multiplied by to make room for the sequence in the integer.
_YEAR_SHIFT = 10**_DIGITS_OF_EACH_PART


@dataclass(frozen=True, order=True)
class ContractNumber:
    """Written with 8 digits, as in «20260025»: the year and the sequence. Its order is that of those digits."""

    year: int
    sequence: int

    def __post_init__(self) -> None:
        if not _YEAR_SHIFT // 10 <= self.year < _YEAR_SHIFT:
            raise ValueError(f"the year of a contract number has {_DIGITS_OF_EACH_PART} digits, not {self.year}")
        if not 0 < self.sequence < _YEAR_SHIFT:
            raise ValueError(
                f"the sequence of a contract number fits in {_DIGITS_OF_EACH_PART} digits and starts at 1, "
                f"not {self.sequence}"
            )

    @classmethod
    def following(cls, last: Self | None, year: int) -> Self:
        """The number of a new job created in `year`, after `last`, the last one of the sequence, or None."""
        return cls(year, FIRST_SEQUENCE_NUMBER if last is None else last.sequence + 1)

    @classmethod
    def from_int(cls, value: int) -> Self:
        """The number written as an integer, such as 20260025."""
        return cls(*divmod(value, _YEAR_SHIFT))

    def __int__(self) -> int:
        return self.year * _YEAR_SHIFT + self.sequence

    def __str__(self) -> str:
        return str(int(self))
