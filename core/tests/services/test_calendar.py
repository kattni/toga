from datetime import datetime, timedelta

import pytest

from toga_dummy.utils import assert_action_performed_with


def test_add_event(app):
    """An event can be added to the user's calendar, but can't end before it starts."""
    # The calendar service round-trips the app instance
    assert app.calendar.app == app

    start = datetime(2027, 5, 14, 10, 30)
    end = start + timedelta(minutes=30)
    assert app.loop.run_until_complete(
        app.calendar.add_event(
            "Talk", start, end, location="Room 101", notes="About Toga"
        )
    )
    assert_action_performed_with(
        app.calendar,
        "add event",
        title="Talk",
        start=start,
        end=end,
        location="Room 101",
        notes="About Toga",
    )

    with pytest.raises(ValueError, match=r"An event can't end before it starts\."):
        app.calendar.add_event("Talk", end, start)
