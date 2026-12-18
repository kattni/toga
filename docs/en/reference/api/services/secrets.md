{{ component_header("Secrets") }}

## Usage

Apps often need to keep a password or token between runs; for example, the token an app receives when the user signs in to its server. The [`toga.App.secrets`][] attribute stores these in the platform's secure storage, rather than in a plain file:

```python
# Store a secret, replacing any secret already stored under that key.
await app.secrets.set("api_token", token)

# Read it back. Returns None if no secret is stored under that key.
token = await app.secrets.get("api_token")

# Delete it. Does nothing if no secret is stored under that key.
await app.secrets.delete("api_token")
```

The methods are asynchronous, because the platform's secure storage can make a call wait; for example, while macOS asks the user to unlock their keychain. The calls run in a background thread, one at a time, in the order they were made.

Keys and values are converted to strings, and a value of `None` is stored as an empty string. To keep several values together, combine them into one string; for example, with `json.dumps()`. A value can be at most 2560 bytes when encoded as UTF-16, which is 1280 characters of most text. That's the most that Windows can store, and the same limit applies on every platform.

Secrets are stored under the app's [`app_id`][toga.App.app_id], so two apps can use the same key without interfering with each other.

### Errors

If the platform's secure storage reports a failure, the call raises a [`SecretsError`][toga.services.secrets.SecretsError], or one of these subclasses:

- [`SecretsLockedError`][toga.services.secrets.SecretsLockedError]: the secure storage is locked. For example, a user may decline to unlock their keychain.
- [`UnreadableSecretError`][toga.services.secrets.UnreadableSecretError]: a secret is stored, but can't be read. Deleting or replacing the secret clears the error.
- [`SecretsUnavailableError`][toga.services.secrets.SecretsUnavailableError]: there's no secure storage on this system.

## Notes

- On macOS, secrets are stored as password items in the user's login keychain. If the keychain is locked, macOS asks the user to unlock it.
- On Windows, secrets are stored in the Credential Manager.
- On Linux, secrets are stored using the Secret Service, which desktops such as GNOME and KDE provide. If the user's keyring is locked, they're asked to unlock it. If no Secret Service is running, such as in a session over SSH, calls raise [`SecretsUnavailableError`][toga.services.secrets.SecretsUnavailableError].
- The Textual backend uses the secure storage of the platform it's running on.

## Reference

::: toga.services.secrets.Secrets

::: toga.services.secrets.SecretsError

::: toga.services.secrets.SecretsLockedError

::: toga.services.secrets.UnreadableSecretError

::: toga.services.secrets.SecretsUnavailableError
