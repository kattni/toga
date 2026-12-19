import warnings

from android.app import Activity
from android.content import ActivityNotFoundException, Intent
from android.provider import CalendarContract
from java import jlong


class Calendar:
    def __init__(self, interface):
        self.interface = interface

    def add_event(self, result, title, start, end, location, notes):
        # Hand the event to the user's calendar app. This doesn't need any
        # permission.
        intent = Intent(Intent.ACTION_INSERT)
        intent.setData(CalendarContract.Events.CONTENT_URI)
        # Android wants milliseconds since the epoch.
        begin_ms = jlong(int(start.timestamp() * 1000))
        end_ms = jlong(int(end.timestamp() * 1000))
        intent.putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, begin_ms)
        intent.putExtra(CalendarContract.EXTRA_EVENT_END_TIME, end_ms)
        # Only add the details that were provided.
        for key, value in [
            (CalendarContract.Events.TITLE, title),
            (CalendarContract.Events.EVENT_LOCATION, location),
            (CalendarContract.Events.DESCRIPTION, notes),
        ]:
            if value:
                intent.putExtra(key, value)

        def event_added(code, data):
            # Calendar apps don't usually report a save: Etar, for one, returns
            # RESULT_CANCELED whether the event was saved or not. So only a reported
            # save means anything.
            result.set_result(True if code == Activity.RESULT_OK else None)

        try:
            self.interface.app._impl.start_activity(intent, on_complete=event_added)
        except ActivityNotFoundException:
            warnings.warn("No calendar app is available", stacklevel=2)
            result.set_result(None)
