from __future__ import annotations

import asyncio
import contextlib
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, Any

from toga.platform import get_factory

if TYPE_CHECKING:
    from toga.app import App

# The largest value Windows' Credential Manager can store, in bytes of UTF-16. The
# same limit applies on every platform, so an app that works on one works on all.
MAX_VALUE_SIZE = 2560


class SecretsError(Exception):
    """The platform's secure storage reported a failure."""


class SecretsLockedError(SecretsError):
    """The secure storage is locked.

    On iOS, secrets can't be read until the device has been unlocked once since it
    restarted. On macOS and Linux, the user's keychain may be locked, and the user may
    decline to unlock it.
    """


class SecretsUnavailableError(SecretsError):
    """No secure storage is available; for example, on Linux when no Secret Service
    is running."""


class UnreadableSecretError(SecretsError):
    """A secret is stored, but can't be read.

    On Android, this happens if the key that encrypted the secret has been lost.
    Deleting or replacing the secret clears the error.
    """


class KeyringSecrets:
    """Secrets implementation backed by keyring.

    Backends subclass this, and set `keyring_class` to the keyring backend for their
    platform.
    """

    #: The keyring backend class that stores secrets.
    keyring_class: type

    #: Exceptions, other than keyring's own, that mean a stored secret can't be read.
    unreadable_errors: tuple[type[Exception], ...] = ()

    #: Exceptions, other than keyring's own, that mean any other failure.
    other_errors: tuple[type[Exception], ...] = ()

    def __init__(self, interface):
        self.interface = interface
        self._keyring = None

    @property
    def _service(self):
        # Secrets are stored under the app's ID, so apps can't see each other's.
        return self.interface.app.app_id

    def _backend(self):
        if self._keyring is None:
            if not self.keyring_class.viable:
                raise SecretsUnavailableError(
                    f"{self.keyring_class.name} isn't available on this system."
                )
            self._keyring = self.keyring_class()
        return self._keyring

    @contextlib.contextmanager
    def _translated_errors(self):
        # keyring is a dependency of the backends that need it, not of toga-core; it
        # can only be imported if this implementation is used.
        from keyring.errors import KeyringError, KeyringLocked

        try:
            yield
        except KeyringLocked as e:
            raise SecretsLockedError(str(e)) from e
        except self.unreadable_errors as e:
            raise UnreadableSecretError(str(e)) from e
        except (KeyringError, *self.other_errors) as e:
            raise SecretsError(str(e)) from e

    def set(self, key, value):
        with self._translated_errors():
            self._backend().set_password(self._service, key, value)

    def get(self, key):
        with self._translated_errors():
            return self._backend().get_password(self._service, key)

    def delete(self, key):
        from keyring.errors import PasswordDeleteError

        with self._translated_errors():
            backend = self._backend()
            try:
                backend.delete_password(self._service, key)
            except PasswordDeleteError:
                # keyring raises this when nothing is stored, which isn't a failure
                # here; but if the secret is still there, the delete really failed.
                if backend.get_password(self._service, key) is not None:
                    raise


def _key(key: object) -> str:
    key = str(key)
    if not key:
        raise ValueError("A secret's key can't be empty.")
    return key


class Secrets:
    def __init__(self, app: App):
        self.factory = get_factory()
        self._app = app
        self._impl = self.factory.Secrets(self)
        # Every call runs on this one thread: the platforms' secure storage can block,
        # and one thread keeps calls in order.
        self._executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="toga-secrets"
        )

    @property
    def app(self) -> App:
        """The app with which the secret store is associated."""
        return self._app

    async def _run(self, method, *args):
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self._executor, method, *args)

    async def set(self, key: Any, value: Any) -> None:
        """Store a secret, replacing any secret already stored under the same key.

        :param key: The name of the secret. It will be converted to a string, and
            can't be empty.
        :param value: The secret to store. It will be converted to a string; `None`
            is stored as an empty string.
        :raises ValueError: If the key is empty, or the value is longer than 2560
            bytes when encoded as UTF-16 (1280 characters of most text).
        """
        value = "" if value is None else str(value)
        if len(value.encode("utf-16-le")) > MAX_VALUE_SIZE:
            raise ValueError(
                f"A secret can't be longer than {MAX_VALUE_SIZE} bytes in UTF-16."
            )
        await self._run(self._impl.set, _key(key), value)

    async def get(self, key: Any) -> str | None:
        """Retrieve a secret.

        :param key: The name of the secret. It will be converted to a string, and
            can't be empty.
        :returns: The stored secret, or `None` if no secret is stored under that key.
        :raises ValueError: If the key is empty.
        """
        return await self._run(self._impl.get, _key(key))

    async def delete(self, key: Any) -> None:
        """Delete a secret.

        If no secret is stored under that key, this is a no-op.

        :param key: The name of the secret. It will be converted to a string, and
            can't be empty.
        :raises ValueError: If the key is empty.
        """
        await self._run(self._impl.delete, _key(key))
