from pathlib import Path

import ecdsa


KEYS_DIR = Path(__file__).resolve().parent / "keys"
PRIVATE_KEY_FILE = KEYS_DIR / "privateKey.pem"
PUBLIC_KEY_FILE = KEYS_DIR / "publicKey.pem"


class ECCCipher:
    def __init__(self):
        KEYS_DIR.mkdir(parents=True, exist_ok=True)

    def generate_keys(self):
        sk = ecdsa.SigningKey.generate()
        vk = sk.get_verifying_key()

        PRIVATE_KEY_FILE.write_bytes(sk.to_pem())
        PUBLIC_KEY_FILE.write_bytes(vk.to_pem())

    def load_keys(self):
        if not PRIVATE_KEY_FILE.exists() or not PUBLIC_KEY_FILE.exists():
            self.generate_keys()

        sk = ecdsa.SigningKey.from_pem(PRIVATE_KEY_FILE.read_bytes())
        vk = ecdsa.VerifyingKey.from_pem(PUBLIC_KEY_FILE.read_bytes())
        return {"private_key": sk, "public_key": vk}

    def sign(self, message, key):
        if not message:
            raise ValueError("Message is required.")
        return key.sign(message.encode("utf-8"))

    def verify(self, message, signature, key):
        if not message:
            raise ValueError("Message is required.")
        try:
            return key.verify(signature, message.encode("utf-8"))
        except ecdsa.BadSignatureError:
            return False
