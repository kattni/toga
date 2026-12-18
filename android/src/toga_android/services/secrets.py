from keyrings.mobile.android import Keyring, UnreadablePasswordError

from toga.services.secrets import KeyringSecrets


class Secrets(KeyringSecrets):
    keyring_class = Keyring
    unreadable_errors = (UnreadablePasswordError,)
