from enum import Enum, auto

from travertino.constants import *  # noqa: F403  pragma: no cover
from typing_extensions import sentinel


class Direction(Enum):
    """The direction a given property should act."""

    HORIZONTAL = 0
    VERTICAL = 1


class Baseline(Enum):
    """The meaning of a Y coordinate when drawing text."""

    ALPHABETIC = auto()
    """Alphabetic baseline of the first line"""
    TOP = auto()
    """Top of text"""
    MIDDLE = auto()
    """Middle of text"""
    BOTTOM = auto()
    """Bottom of text"""


class FillRule(Enum):
    """The rule to use when filling paths."""

    EVENODD = 0
    NONZERO = 1


##########################################################################
# Camera
##########################################################################


class BarcodeFormat(Enum):
    """The types of barcodes that can be detected during scanning."""

    QR = auto()
    CODE128 = auto()
    EAN13 = auto()
    EAN8 = auto()
    PDF417 = auto()
    AZTEC = auto()
    DATA_MATRIX = auto()

    def __str__(self) -> str:
        return self.name.title()


class ScanTarget(Enum):
    """The target that a [`CameraPreview`][toga.CameraPreview] draws over the camera
    picture, to show where to aim at a barcode."""

    SQUARE = auto()
    """A square in the middle of the picture, for square codes such as QR, Aztec and
    Data Matrix codes."""
    WIDE = auto()
    """A rectangle as wide as `SQUARE` and a third as tall, for long barcodes such as
    EAN-13 and Code 128."""


class FlashMode(Enum):
    """The flash mode to use when capturing photos or videos."""

    # These constant values allow `flash=True` and `flash=False` to work
    AUTO = -1
    OFF = 0
    ON = 1

    def __str__(self) -> str:
        return self.name.title()


# class VideoQuality(Enum):
#     """The quality of the video recording.
#
#     The values of `LOW`, `MEDIUM` and `HIGH` represent specific (platform
#     dependent) resolutions. These resolutions will remain the same over time.
#
#     The values of `CELLULAR` and `WIFI` may change over time to reflect the
#     capabilities of network hardware.
#
#     `HIGHEST` will always refer to the highest quality that the device can
#     record.
#     """
#
#     LOW = 0
#     MEDIUM = 1
#     HIGH = 2
#
#     # Qualitative alternatives to these constants
#     CELLULAR = 0
#     WIFI = 1
#     HIGHEST = 2

##########################################################################
# Window States
##########################################################################


class WindowState(Enum):
    """The possible window states of an app.

    NOTE: Some platforms do not fully support all states; see the [`toga.Window`][]'s
    platform notes for details.
    """

    NORMAL = 0
    """The `NORMAL` state represents the default state of the window or app when it is
    not in any other specific window state."""

    MINIMIZED = 1
    """`MINIMIZED` state is when the window isn't currently visible, although it will
    appear in any operating system's list of active windows.
    """

    MAXIMIZED = 2
    """The window is the largest size it can be on the screen with title bar and window
    chrome still visible.
    """

    FULLSCREEN = 3
    """`FULLSCREEN` state is when the window title bar and window chrome remain
    hidden; But app menu and toolbars remain visible.
    """

    PRESENTATION = 4
    """`PRESENTATION` state is when the window title bar, window chrome, app menu
    and toolbars all remain hidden.

    A good example is a slideshow app in presentation mode - the only visible content
    is the slide.
    """


##########################################################################
# Text input
##########################################################################


class Autofill(Enum):
    """What a text input holds, so the platform's password manager can fill it.

    See [`TextInput.autofill`][toga.TextInput.autofill].
    """

    USERNAME = auto()
    """The name of the user's account. Use this on a sign-in form even if the account
    name is an email address."""

    EMAIL = auto()
    """An email address that isn't an account name, such as the address on a contact
    form."""

    CURRENT_PASSWORD = auto()
    """The account's existing password, on a sign-in form."""

    NEW_PASSWORD = auto()
    """A new password for the account, on a sign-up or change-password form."""


##########################################################################
# Accessibility
##########################################################################


DECORATIVE = sentinel("DECORATIVE", repr="<toga.constants.DECORATIVE>")
"""A value for [`Widget.alt_label`][toga.Widget.alt_label] that marks a widget as purely
decorative, hiding it from screen readers and other assistive technology."""


##########################################################################
# Alarms
##########################################################################


class NotificationLevel(Enum):
    """How strongly a notification gets the user's attention.

    Levels are ordered from least to most intrusive. If a platform can't show a
    notification at the requested level, or the app doesn't have permission to, the
    notification uses the highest level available.
    """

    PASSIVE = 0
    """Silent; the notification goes straight to the notification list."""

    NORMAL = 1
    """A banner, with the default notification sound."""

    TIME_SENSITIVE = 2
    """Stays on screen, and gets through Focus or Do Not Disturb modes, where the
    platform allows."""

    ALARM = 3
    """Full screen, with an alarm sound, where the platform allows."""


class AlarmDelivery(Enum):
    """How an alarm reached its handler."""

    ON_TIME = 0
    """The app was in the foreground when the alarm came due."""

    ACTIVATED = 1
    """The app was closed or in the background when the alarm came due, so the platform
    showed the alarm's notification, and the user tapped it."""

    MISSED = 2
    """The alarm came due while the app was closed or in the background, and the user
    didn't tap its notification. The handler is called the next time the app starts, or
    comes to the foreground."""


##########################################################################
# Push messages
##########################################################################


class PushDelivery(Enum):
    """How a push message reached the app."""

    RECEIVED = 0
    """The message arrived while the app was in the foreground."""

    ACTIVATED = 1
    """The user tapped the message's notification."""
