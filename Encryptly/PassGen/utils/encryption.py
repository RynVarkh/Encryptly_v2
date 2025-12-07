import base64
import os
from django.conf import settings

try:
    from cryptography.fernet import Fernet
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

def get_key():
    """
    Get encryption key from settings or environment.
    If not found, generates a new one (Note: this is volatile if not saved!).
    """
    key = getattr(settings, 'ENCRYPTION_KEY', os.environ.get('ENCRYPTION_KEY'))
    if not key:
        # For development/demo, we can generate one, but it should be static
        # In production this must be set.
        # We'll use a hardcoded fallback for the sandbox if not set, to ensure persistence across simple runs
        # DO NOT USE THIS IN PRODUCTION
        return b'8ko5zKjjA_t047-z-d_cZq9o_uCl5_gFz9eqY1kZ5qE=' 
    return key if isinstance(key, bytes) else key.encode()

class Encryptor:
    def __init__(self):
        self.key = get_key()
        if HAS_CRYPTO:
            self.cipher = Fernet(self.key)
    
    def encrypt(self, text):
        if not text:
            return ""
        if HAS_CRYPTO:
            return self.cipher.encrypt(text.encode()).decode()
        else:
            # Fallback (INSECURE - JUST FOR DEMO IF LIBRARY MISSING)
            return "NO_CRYPTO:" + base64.b64encode(text.encode()).decode()
            
    def decrypt(self, text):
        if not text:
            return ""
        if HAS_CRYPTO:
            try:
                return self.cipher.decrypt(text.encode()).decode()
            except Exception:
                return "[Decryption Failed]"
        else:
            if text.startswith("NO_CRYPTO:"):
                return base64.b64decode(text.split(":", 1)[1]).decode()
            return text
