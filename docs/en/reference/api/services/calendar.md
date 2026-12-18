{{ component_header("Calendar") }}

## Usage

The [`toga.App.calendar`][] attribute lets an app offer an event to the user's calendar. The platform shows its own screen for adding an event, filled in with the details the app provides. The user can change the details, and choose a calendar, before saving the event.

Adding an event is *asynchronous*, so it must be `await`-ed inside an asynchronous handler:

```python
from datetime import datetime

import toga


class MyApp(toga.App):
    ...

    async def add_talk(self, widget, **kwargs):
        saved = await self.calendar.add_event(
            "Talk",
            start=datetime(2027, 5, 14, 10, 30),
            end=datetime(2027, 5, 14, 11, 0),
            location="Room 101",
        )
```

`add_event()` returns `True` if the user saved the event, and `False` if they canceled. Some platforms can't tell which; on those, it returns `None`.

The app doesn't need permission to use the user's calendar, and it can't read the event back after it's saved.

## Notes { #calendar-notes }

- On iOS 17 or later, `add_event()` doesn't need any permission. If the app also supports iOS 16 or earlier, `NSCalendarsUsageDescription`, `NSRemindersUsageDescription` and `NSContactsUsageDescription` must be defined in the app's `Info.plist` file.
- On Android, the event is added by the user's calendar app. Calendar apps don't usually report whether the event was saved, so `add_event()` returns `None` unless the calendar app reports a save. It also returns `None` if no calendar app is installed.

## Reference

::: toga.services.calendar.Calendar
