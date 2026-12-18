from keyring.backends.macOS import Keyring

from toga.secrets import KeyringSecrets


class Secrets(KeyringSecrets):
    keyring_class = Keyring
