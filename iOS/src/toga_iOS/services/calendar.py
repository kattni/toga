from rubicon.objc import NSObject, objc_method

import toga

# for classes that need to be monkeypatched for testing
from toga_iOS import libs as iOS
from toga_iOS.libs import (
    EKEvent,
    EKEventEditViewAction,
    EKEventStore,
    NSDate,
)


class TogaEventEditViewDelegate(NSObject):
    @objc_method
    def eventEditViewController_didCompleteWithAction_(
        self, controller, action: int
    ) -> None:
        controller.dismissViewControllerAnimated(True, completion=None)
        self.result.set_result(action == EKEventEditViewAction.Saved)


class Calendar:
    def __init__(self, interface):
        self.interface = interface

        # On iOS 17 and later, the editor runs outside the app, so the app doesn't
        # need access to the user's calendars. The store is only needed to create
        # the event.
        self.event_store = EKEventStore.alloc().init()

    def add_event(self, result, title, start, end, location, notes):
        event = EKEvent.eventWithEventStore(self.event_store)
        event.title = title
        event.startDate = NSDate.dateWithTimeIntervalSince1970(start.timestamp())
        event.endDate = NSDate.dateWithTimeIntervalSince1970(end.timestamp())
        event.location = location
        event.notes = notes

        self.native = iOS.EKEventEditViewController.new()
        self.native.eventStore = self.event_store
        self.native.event = event

        # The controller only holds a weak reference to its delegate.
        self.delegate = TogaEventEditViewDelegate.alloc().init()
        self.delegate.result = result
        self.native.editViewDelegate = self.delegate

        root_controller = toga.App.app.current_window._impl.native.rootViewController
        root_controller.presentViewController(
            self.native, animated=True, completion=None
        )
