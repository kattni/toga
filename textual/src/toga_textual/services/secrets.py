import sys

from toga.services.secrets import KeyringSecrets

# Textual runs in a terminal, so it uses the secure storage of whichever platform
# it's running on.
if sys.platform == "darwin":
    from keyring.backends.macOS import Keyring

    class Secrets(KeyringSecrets):
        keyring_class = Keyring

elif sys.platform == "win32":
    from keyring.backends.Windows import WinVaultKeyring
    from win32ctypes.pywin32 import pywintypes

    class Secrets(KeyringSecrets):
        keyring_class = WinVaultKeyring
        # keyring lets Windows' errors through, except for "not found".
        other_errors = (pywintypes.error,)

else:
    from keyring.backends.SecretService import Keyring

    class Secrets(KeyringSecrets):
        keyring_class = Keyring
