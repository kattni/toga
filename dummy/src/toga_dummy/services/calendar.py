from ..utils import LoggedObject


class Calendar(LoggedObject):
    def __init__(self, interface):
        self.interface = interface

    def add_event(self, result, title, start, end, location, notes):
        self._action(
            "add event",
            title=title,
            start=start,
            end=end,
            location=location,
            notes=notes,
        )
        # The user saves the event.
        result.set_result(True)
