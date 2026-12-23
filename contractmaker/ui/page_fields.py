"""The fields of a page that save on being left, for the actions that need everything written to be in the job."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol


class Removable(Protocol):
    """What tells whether a field is still in the page, as any NiceGUI element does."""

    @property
    def is_deleted(self) -> bool: ...


@dataclass(frozen=True)
class _PageField:
    element: Removable
    has_pending: Callable[[], bool]
    take: Callable[[], None]


class PageFields:
    """Knows which fields of a page have something written that the job has not taken.

    A field takes what is written in it on being left, but the browser may send the click on a button before that
    leaving. An action on the whole job asks here first.
    """

    def __init__(self) -> None:
        self._fields: list[_PageField] = []

    def add(self, element: Removable, has_pending: Callable[[], bool], take: Callable[[], None]) -> None:
        """Register a field: `has_pending` tells whether something written in it is not in the job, and `take` does
        what leaving it does."""
        self._fields.append(_PageField(element, has_pending, take))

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
