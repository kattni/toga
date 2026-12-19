import contextlib
from datetime import datetime, timedelta

import pytest

from ..conftest import skip_on_platforms

skip_on_platforms(
    "macOS",
    "linux",
    "windows",
    reason="Calendar is only implemented on mobile.",
    allow_module_level=True,
)


@pytest.mark.parametrize("action", ["cancel", "save", "no app"])
async def test_add_event(app, app_probe, monkeypatch, action):
    """An event can be added to the user's calendar, which reports if it was saved."""
    app_probe.setup_calendar_event_result(monkeypatch, action)

    start = datetime(2027, 5, 14, 10, 30)
    with (
        pytest.warns(UserWarning, match=r"No calendar app is available")
        if action == "no app"
        else contextlib.nullcontext()
    ):
        result = app.calendar.add_event(
            "Talk", start, start + timedelta(minutes=30), location="Room 101"
        )
    actual = await result

    if action == "save":
        assert actual is True
    elif action == "cancel":
        assert actual is app_probe.calendar_event_canceled_result
    else:
        assert actual is None
