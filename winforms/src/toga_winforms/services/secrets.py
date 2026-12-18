from keyring.backends.Windows import WinVaultKeyring
from win32ctypes.pywin32 import pywintypes

from toga.services.secrets import KeyringSecrets


class Secrets(KeyringSecrets):
    keyring_class = WinVaultKeyring
    # keyring lets Windows' errors through, except for "not found".
    other_errors = (pywintypes.error,)
