from pathlib import Path
from unittest.mock import Mock

import pytest
from rubicon.objc import NSObject, ObjCClass, objc_property

from toga_iOS import libs as iOS
from toga_iOS.libs import (
    NSURL,
    EKEventEditViewAction,
    NSDate,
    NSFileManager,
    NSRunLoop,
    NSSearchPathDirectory,
    NSSearchPathDomainMask,
    NSUserActivityTypeBrowsingWeb,
    UIApplication,
    UIViewController,
)

from .dialogs import DialogsMixin
from .probe import BaseProbe

NSSet = ObjCClass("NSSet")
NSUserActivity = ObjCClass("NSUserActivity")


class TogaTestURLContext(NSObject):
    # Only iOS can create a UIOpenURLContext; the app only reads its URL.
    URL = objc_property()


class AppProbe(BaseProbe, DialogsMixin):
    supports_key = False
    supports_dark_mode = True
    edit_menu_noop_enabled = False
    supports_psutil = False
    beep_delay = 0.1
    calendar_event_canceled_result = False

    # iOS doesn't have user-space folders.
    desktop_path = None
    documents_path = None
    downloads_path = None
    pictures_path = None

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.native = self.app._impl.native
        assert isinstance(self.native, UIApplication)

    def get_path(self, search_path):
        file_manager = NSFileManager.defaultManager
        urls = file_manager.URLsForDirectory(
            search_path, inDomains=NSSearchPathDomainMask.User
        )
        return Path(urls[0].path)

    @property
    def config_path(self):
        return self.get_path(NSSearchPathDirectory.ApplicationSupport) / "Config"

    @property
    def data_path(self):
        return self.get_path(NSSearchPathDirectory.Documents)

    @property
    def cache_path(self):
        return self.get_path(NSSearchPathDirectory.Cache)

    @property
    def logs_path(self):
        return self.get_path(NSSearchPathDirectory.ApplicationSupport) / "Logs"

    def assert_app_icon(self, icon):
        pytest.xfail("iOS apps don't have app icons at runtime")

    def assert_dialog_in_focus(self, dialog):
        root_view_controller = self.native.keyWindow.rootViewController
        assert root_view_controller.presentedViewController == dialog._impl.native, (
            "The dialog is not in focus"
        )

    def assert_system_menus(self):
        pytest.skip("Menus not implemented on iOS")

    def activate_menu_about(self):
        pytest.skip("Menus not implemented on iOS")

    def activate_menu_visit_homepage(self):
        pytest.skip("Menus not implemented on iOS")

    def assert_menu_item(self, path, enabled):
        pytest.skip("Menus not implemented on iOS")

    def assert_menu_order(self, path, expected):
        pytest.skip("Menus not implemented on iOS")

    def enter_background(self):
        scene = self.app.current_window._impl.native.windowScene
        scene.delegate.sceneWillResignActive(scene)
        scene.delegate.sceneDidEnterBackground(scene)

    def enter_foreground(self):
        scene = self.app.current_window._impl.native.windowScene
        scene.delegate.sceneWillEnterForeground(scene)

    def terminate(self):
        self.native.delegate.applicationWillTerminate(self.native)

    def open_url(self, url):
        """Open a link to the running app, as iOS does for a universal link, or a link
        with the app's own URL scheme."""
        scene = self.app.current_window._impl.native.windowScene
        if url.startswith("https:"):
            # Handoff also continues activities, but they aren't links.
            handoff = NSUserActivity.alloc().initWithActivityType("org.beeware.handoff")
            scene.delegate.scene(scene, continueUserActivity=handoff)

            activity = NSUserActivity.alloc().initWithActivityType(
                NSUserActivityTypeBrowsingWeb
            )
            activity.webpageURL = NSURL.URLWithString(url)
            scene.delegate.scene(scene, continueUserActivity=activity)
        else:
            context = TogaTestURLContext.alloc().init()
            context.URL = NSURL.URLWithString(url)
            scene.delegate.scene(scene, openURLContexts=NSSet.setWithObject(context))

    def rotate(self):
        raise pytest.xfail("Impossible to simulate device rotation on iOS")

    def has_status_icon(self, status_icon):
        pytest.xfail("Status icons not implemented on iOS")

    def status_menu_items(self, status_icon):
        pytest.xfail("Status icons not implemented on iOS")

    def activate_status_icon_button(self, item_id):
        pytest.xfail("Status icons not implemented on iOS")

    def activate_status_menu_item(self, item_id, title):
        pytest.xfail("Status icons not implemented on iOS")

    async def assert_event_loop(self):
        pytest.skip("Test not implemented for this platform")

    def setup_calendar_event_result(self, monkeypatch, action):
        if action == "no app":
            pytest.skip("The calendar event editor is part of iOS")

        # The real editor runs in another process, which can take more than a second
        # to start, and it can't be closed until it has appeared. Show a plain view
        # controller in its place.
        editor = UIViewController.new()
        monkeypatch.setattr(
            iOS, "EKEventEditViewController", Mock(**{"new.return_value": editor})
        )

        calendar = self.app.calendar._impl
        orig_add_event = calendar.add_event

        def automated_add_event(result, **kwargs):
            orig_add_event(result, **kwargs)

            # The editor slides into view. Wait for it to finish appearing, without
            # blocking the event loop; it can't be closed until then.
            NSRunLoop.currentRunLoop.runUntilDate(
                NSDate.dateWithTimeIntervalSinceNow(1.0)
            )
            try:
                root_controller = (
                    self.app.current_window._impl.native.rootViewController
                )
                assert root_controller.presentedViewController == editor, (
                    "The calendar event editor isn't displayed"
                )
                # Close the editor without animating, so the next test can present,
                # then finish it the way the editor would.
                root_controller.dismissViewControllerAnimated(False, completion=None)
                editor.editViewDelegate.eventEditViewController(
                    editor,
                    didCompleteWithAction=(
                        EKEventEditViewAction.Saved
                        if action == "save"
                        else EKEventEditViewAction.Canceled
                    ),
                )
            except Exception as e:
                result.set_exception(e)

        monkeypatch.setattr(calendar, "add_event", automated_add_event)
