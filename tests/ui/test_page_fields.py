"""The register of the fields of a page: which of them have something that the job has not taken."""

from dataclasses import dataclass, field

from contractmaker.ui.page_fields import PageFields


@dataclass
class _Field:
    """A field with what has been written in it and not taken, which it takes if it is valid."""

    pending: bool = False
    valid: bool = True
    is_deleted: bool = False
    taken: list[str] = field(default_factory=list)

    def take(self) -> None:
        self.taken.append("taken")
        if self.valid:
            self.pending = False


def _register(*fields: _Field) -> PageFields:
    page_fields = PageFields()
    for each in fields:
        page_fields.add(each, lambda each=each: each.pending, each.take)
    return page_fields


def test_only_the_fields_with_something_pending_are_taken() -> None:
    """RNF-7, RF-22: a field left as the job has it is not touched, so an old value never undoes a newer one."""
    pending, untouched = _Field(pending=True), _Field()

    assert _register(pending, untouched).take_pending()

    assert pending.taken == ["taken"]
    assert untouched.taken == []


def test_a_value_that_is_not_valid_stays_pending() -> None:
    """RF-22: what a field cannot take is still not in the job, and the rest are taken all the same."""
    invalid, valid = _Field(pending=True, valid=False), _Field(pending=True)
    page_fields = _register(invalid, valid)

    assert not page_fields.take_pending()
    assert valid.taken == ["taken"]
    assert not page_fields.take_pending()
    assert invalid.taken == ["taken", "taken"]


def test_a_deleted_field_no_longer_counts() -> None:
    """RF-22: the field of a row that has been removed neither is taken nor keeps the contract from being generated."""
    removed = _Field(pending=True, valid=False, is_deleted=True)

    assert _register(removed).take_pending()
    assert removed.taken == []


def test_a_field_deleted_by_taking_another_one_no_longer_counts() -> None:
    """RF-22: taking a field may remove the row of another one, of something removed in another tab."""
    removed = _Field(pending=True)

    def take_and_remove() -> None:
        first.pending = False
        removed.is_deleted = True

    first = _Field(pending=True)
    page_fields = PageFields()
    page_fields.add(first, lambda: first.pending, take_and_remove)
    page_fields.add(removed, lambda: removed.pending, removed.take)

    assert page_fields.take_pending()
    assert removed.taken == []
