"""The fields of a page that save on being left, for the actions that need everything written to be in the job."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from contractmaker.domain.contract import ContractObstacle


class Removable(Protocol):
    """What tells whether a field is still in the page, as any NiceGUI element does."""

    @property
    def is_deleted(self) -> bool: ...


@dataclass(frozen=True)
class Correction:
    """A value written in a field that is not valid, as the notice of an action that needs it tells it."""

    # What has to be corrected, as it follows "Corrige".
    what: str
    # What the job may seem to lack because it has not taken the value, which is not told too.
    replaces: tuple[ContractObstacle, ...]
    # Where it is in the page, to tell several in their order.
    place: tuple[int, ...]


@dataclass(frozen=True)
class _PageField:
    element: Removable
    has_pending: Callable[[], bool]
    take: Callable[[], None]
    correction: Callable[[], Correction | None]


class PageFields:
    """Knows which fields of a page have something written that the job has not taken.

    A field takes what is written in it on being left, but the browser may send the click on a button before that
    leaving. An action on the whole job asks here first.
    """

    def __init__(self) -> None:
        self._fields: list[_PageField] = []

    def add(
        self,
        element: Removable,
        has_pending: Callable[[], bool],
        take: Callable[[], None],
        correction: Callable[[], Correction | None] = lambda: None,
    ) -> None:
        """Register a field: `has_pending` tells whether something written in it is not in the job, `take` does what
        leaving it does and `correction` tells what to correct if it has not been taken because it is not valid."""
        self._fields.append(_PageField(element, has_pending, take, correction))

    def corrections(self) -> list[Correction]:
        """What has to be corrected, in the order of the page. It takes nothing."""
        self._forget_deleted()
        found = [field.correction() for field in self._fields if field.has_pending()]
        return sorted((each for each in found if each is not None), key=lambda each: each.place)

    def take_pending(self) -> bool:
        """Take what is pending, as if each of those fields were left. False if something is still not in the job,
        because it is not valid."""
        self._forget_deleted()
        for field in self._fields:
            # Taking one may have removed the row of another.
            if not field.element.is_deleted and field.has_pending():
                field.take()
        self._forget_deleted()
        return not any(field.has_pending() for field in self._fields)

    def _forget_deleted(self) -> None:
        self._fields = [field for field in self._fields if not field.element.is_deleted]
