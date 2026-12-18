from keyring.backends.SecretService import Keyring

from toga.services.secrets import KeyringSecrets


class Secrets(KeyringSecrets):
    keyring_class = Keyring
