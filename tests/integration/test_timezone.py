"""The application works with Spain's time, whatever the computer's time zone (ADR-0015)."""

from datetime import datetime
from zoneinfo import ZoneInfo


def test_local_time_is_madrid_time() -> None:
    """RF-29, ADR-0015: the local time inside the container is Europe/Madrid's."""
    local = datetime.now().astimezone()
    madrid = local.astimezone(ZoneInfo("Europe/Madrid"))
    assert local.utcoffset() == madrid.utcoffset()
    assert local.tzname() == madrid.tzname()
