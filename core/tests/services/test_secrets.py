import pytest
from keyring.errors import KeyringError, KeyringLocked, PasswordDeleteError

from toga.services.secrets import (
    SecretsError,
    SecretsLockedError,
    SecretsUnavailableError,
    UnreadableSecretError,
)
from toga_dummy.services.secrets import (
    DummyBackendError,
    DummyKeyring,
    DummyUnreadableError,
)


async def test_secrets(app):
    """A secret can be stored, replaced, read and deleted."""
    secrets = app.secrets
    # The secret store is created once, and round-trips the app.
    assert app.secrets is secrets
    assert secrets.app == app

    assert await secrets.get("token") is None

    await secrets.set("token", "first")
    assert await secrets.get("token") == "first"
    # Secrets are stored under the app's ID.
    assert secrets._impl._keyring.passwords == {(app.app_id, "token"): "first"}

    await secrets.set("token", "second")
    assert await secrets.get("token") == "second"

    await secrets.delete("token")
    assert await secrets.get("token") is None

    # Deleting a missing secret is a no-op.
    await secrets.delete("token")


async def test_values(app):
    """Keys and values are converted to strings, and values are limited to 2560 bytes
    of UTF-16."""
    await app.secrets.set(42, 3.5)
    assert await app.secrets.get("42") == "3.5"

    await app.secrets.set("token", None)
    assert await app.secrets.get("token") == ""

    await app.secrets.set("token", "x" * 1280)
    assert await app.secrets.get("token") == "x" * 1280

    with pytest.raises(ValueError, match=r"can't be longer than 2560 bytes"):
        await app.secrets.set("token", "x" * 1281)

    with pytest.raises(ValueError, match=r"key can't be empty"):
        await app.secrets.get("")


@pytest.mark.parametrize(
    "method, args, error, toga_error",
    [
        ("get", ["token"], KeyringLocked("Locked"), SecretsLockedError),
        ("get", ["token"], DummyUnreadableError("Unreadable"), UnreadableSecretError),
        ("set", ["token", "new"], KeyringError("Failed"), SecretsError),
        ("set", ["token", "new"], DummyBackendError("Failed"), SecretsError),
        # The delete fails while the secret is still stored.
        ("delete", ["token"], PasswordDeleteError("Failed"), SecretsError),
    ],
)
async def test_errors(app, monkeypatch, method, args, error, toga_error):
    """Failures from keyring raise Toga's exceptions."""
    await app.secrets.set("token", "value")
    monkeypatch.setattr(DummyKeyring, "errors", {f"{method}_password": error})

    with pytest.raises(toga_error, match=str(error)):
        await getattr(app.secrets, method)(*args)


async def test_unavailable(app, monkeypatch):
    """If the keyring backend isn't available, calls raise an exception."""
    monkeypatch.setattr(DummyKeyring, "available", False)

    with pytest.raises(SecretsUnavailableError, match=r"DummyKeyring isn't available"):
        await app.secrets.get("token")
