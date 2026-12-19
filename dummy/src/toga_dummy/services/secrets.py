from typing import ClassVar

from keyring.backend import KeyringBackend
from keyring.compat import properties
from keyring.errors import KeyringError, PasswordDeleteError

from toga.services.secrets import KeyringSecrets


class DummyUnreadableError(KeyringError):
    """Stands in for a keyring backend's error for a secret it can't decrypt."""


class DummyBackendError(Exception):
    """Stands in for an error a keyring backend raises that isn't keyring's own."""


class DummyKeyring(KeyringBackend):
    """An in-memory keyring.

    Tests can make it unavailable, or make one of its methods raise an exception.
    """

    available = True

    #: Exceptions to raise, keyed by method name.
    errors: ClassVar[dict[str, Exception]] = {}

    @properties.classproperty
    def priority(cls):
        if not cls.available:
            raise RuntimeError("The dummy keyring isn't available.")
        return 1

    def __init__(self):
        super().__init__()
        self.passwords = {}

    def _raise_error(self, method):
        if error := self.errors.get(method):
            raise error

    def set_password(self, service, username, password):
        self._raise_error("set_password")
        self.passwords[service, username] = password

    def get_password(self, service, username):
        self._raise_error("get_password")
        return self.passwords.get((service, username))

    def delete_password(self, service, username):
        self._raise_error("delete_password")
        try:
            del self.passwords[service, username]
        except KeyError:
            raise PasswordDeleteError("Password not found") from None


class Secrets(KeyringSecrets):
    keyring_class = DummyKeyring
    unreadable_errors = (DummyUnreadableError,)
    other_errors = (DummyBackendError,)
