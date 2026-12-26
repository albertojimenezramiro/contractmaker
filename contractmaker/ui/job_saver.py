"""Saving a job from its page: the notice when it cannot be saved and the fields saved on being left."""

import logging
from collections.abc import Callable, Iterator
from contextlib import contextmanager

from nicegui import ui

from contractmaker.domain.job import Job, JobLockedError, JobNotSavedError
from contractmaker.open_jobs import OpenJobs
from contractmaker.ui.base import Notice
from contractmaker.ui.page_fields import PageFields

CHANGE_NOT_SAVED = "No se ha podido guardar el cambio. Comprueba que se puede escribir en el directorio de datos."

logger = logging.getLogger(__name__)


class JobSaver(ui.element):
    """Saves a job for all the components of its page, which share this one and its notice.

    It also keeps the register of the fields of the page, `fields`, where each one that saves on being left adds itself.

    It knows whether the page is behind, `is_behind`, because another one has changed the job since it was drawn.

    Another one may also have generated the contract, which locks the job: every change goes inside unless_locked(),
    which then calls `on_locked`, to draw the page again as the job has been left (RF-40).

    What the page calculates from the job is told with on_save() when it may have changed.

    If a change cannot be saved, the notice says so until a save goes well, whichever component asks for it: the whole
    job is saved, so nothing is left pending (RNF-7). The change stays in the job.

    It has to be a direct child of the page: it stays in sight when the page scrolls, but only within its container.

    States (in the state catalog): "no guardado".
    """

    def __init__(self, open_jobs: OpenJobs, job: Job, on_locked: Callable[[], None] | None = None) -> None:
        """Without `on_locked`, as where there is no page to draw again, the error of a locked job is not caught."""
        super().__init__()
        self._open_jobs = open_jobs
        self._job = job
        self._on_locked = on_locked
        self._callbacks: list[Callable[[], None]] = []
        self.fields = PageFields()
        # The changes of the job that this page shows: those made before drawing it and its own ones.
        self._seen_changes = open_jobs.changes_of(job)
        # Above the fields, which would otherwise be drawn over it when they scroll under it.
        self.classes("sticky top-0 z-10")
        with self:
            # In sight while there is a change to save.
            self._not_saved = Notice(CHANGE_NOT_SAVED, "negative")
        self._show_notice(False)

    @property
    def job(self) -> Job:
        return self._job

    @property
    def has_unsaved_change(self) -> bool:
        return bool(self._not_saved.visible)

    def on_save(self, callback: Callable[[], None]) -> None:
        """Call `callback` after each save(), whether it goes well or not, since the change is in the job either way,
        and on each retry(), since the page may then show what another tab has confirmed."""
        self._callbacks.append(callback)

    @property
    def is_behind(self) -> bool:
        return self._seen_changes != self._open_jobs.changes_of(self._job)

    def save(self) -> None:
        # A change of its own does not bring a page left behind up to date.
        was_behind = self.is_behind
        try:
            self._open_jobs.save(self._job)
        except JobNotSavedError:
            # The technical detail, chained to the error, goes only to the log. A warning and not an error: the tool
            # has handled it and told the designer.
            logger.warning("The change to the job could not be saved", exc_info=True)
            self._show_notice(True)
        else:
            self._show_notice(False)
        if not was_behind:
            self._seen_changes = self._open_jobs.changes_of(self._job)
        self._tell()

    @contextmanager
    def unless_locked(self) -> Iterator[None]:
        """Make a change to the job. If it is locked, `on_locked` is called: whether the job refuses what is left of the
        change, which is not done, or nothing gets to it because what was written is not valid."""
        try:
            yield
        except JobLockedError:
            if self._on_locked is None:
                raise
        else:
            if self._on_locked is None or not self._job.is_locked:
                return
        # Last thing the handler does: it takes its component off the page.
        self._on_locked()

    def retry(self) -> None:
        """Save if the last attempt failed. For leaving a field unchanged."""
        if self.has_unsaved_change:
            self.save()
        else:
            self._tell()

    def _tell(self) -> None:
        for callback in self._callbacks:
            callback()

    def _show_notice(self, visible: bool) -> None:
        self._not_saved.set_visibility(visible)
        # Also itself: an empty element would leave a gap in the page.
        self.set_visibility(visible)


def saved_field(
    label: str, saver: JobSaver, change: Callable[[str], None], current: Callable[[], str], *, read_only: bool = False
) -> ui.input:
    """A text field that takes what is changed in it to the job, with `change`, and saves it on being left. `current`
    tells the text the job has.

    Only what has been changed in this page goes to the job: a field left with the text it had is not touched, so that a
    page that still shows an old value never undoes a change made in another one (ADR-0016). Leaving it tries again a
    save that failed (RNF-7).

    A read only field only shows the text: nothing is taken from it (RF-40).
    """
    if read_only:
        return ui.input(label, value=current()).props("readonly")
    # The last text the field took from the job or gave to it, which tells whether it has been changed here. The value
    # of the job would not tell: another page may have changed it since.
    known = current()
    field = ui.input(label, value=known)

    def leave() -> None:
        nonlocal known
        with saver.unless_locked():
            if field.value == known:
                saver.retry()
                return
            change(field.value)
            # The job may keep it otherwise than written, without the spaces at its ends.
            field.value = known = current()
            saver.save()

    saver.fields.add(field, lambda: field.value != known, leave)
    field.on("blur", leave)
    return field
