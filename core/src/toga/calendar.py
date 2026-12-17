from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from toga.handlers import AsyncResult
from toga.platform import get_factory

if TYPE_CHECKING:
    from toga.app import App


class CalendarEventResult(AsyncResult):
    RESULT_TYPE = "calendar event"


class Calendar:
    def __init__(self, app: App):
        self.factory = get_factory()
        self._app = app
        self._impl = self.factory.Calendar(self)

    @property
    def app(self) -> App:
        """The app with which the calendar service is associated."""
        return self._app

    def add_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        location: str | None = None,
        notes: str | None = None,
    ) -> CalendarEventResult:
        """Ask the user to add an event to their calendar.

        Presents the platform's own screen for adding a calendar event, filled in with
        the details provided. The user can change the details and choose a calendar
        before saving the event. The app doesn't need permission to use the user's
        calendar, and can't read the event back after it's saved.

        **This is an asynchronous method**. If you invoke this method in synchronous
        context, it will show the screen for adding the event, but will return
        *immediately*. The return value can be awaited in an asynchronous context, but
        cannot be used directly.

        :param title: The title of the event.
        :param start: When the event starts. A naive datetime is in local time.
        :param end: When the event ends. It can't be earlier than `start`.
        :param location: Where the event takes place.
        :param notes: A description of the event.
        :returns: An asynchronous result; when awaited, returns `True` if the user
            saved the event, and `False` if they canceled. Returns `None` if the
            platform can't report which; see the [platform notes][calendar-notes].
        :raises ValueError: If `end` is earlier than `start`.
        """
        if end < start:
            raise ValueError("An event can't end before it starts.")

        result = CalendarEventResult()
        self._impl.add_event(
            result,
            title=title,
            start=start,
            end=end,
            location=location,
            notes=notes,
        )
        return result
