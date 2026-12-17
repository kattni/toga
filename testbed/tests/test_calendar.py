from datetime import datetime, timedelta

import pytest

from .conftest import skip_on_platforms

skip_on_platforms(
    "macOS",
    "linux",
    "windows",
    reason="Calendar is only implemented on mobile.",
    allow_module_level=True,
)


@pytest.mark.parametrize("saved", [False, True])
async def test_add_event(app, app_probe, monkeypatch, saved):
    """An event can be added to the user's calendar, which reports if it was saved."""
    app_probe.setup_calendar_event_result(monkeypatch, saved)

    start = datetime(2027, 5, 14, 10, 30)
    actual = await app.calendar.add_event(
        "Talk", start, start + timedelta(minutes=30), location="Room 101"
    )

    if saved:
        assert actual is True
    else:
        assert actual is app_probe.calendar_event_canceled_result
