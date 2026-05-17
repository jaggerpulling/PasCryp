import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

AAD = b"authenticated but unencrypted data"

KEY_SIZE   = 16  # bytes (128-bit key)
NONCE_SIZE = 12  # bytes


def encrypt(message: str, master_password: str) -> bytes:
    if isinstance(message, str):
        data = message.encode()
    else:
        data = message

    salt  = os.urandom(SALT_SIZE)   # random, stored in payload
    nonce = os.urandom(NONCE_SIZE)  # random, stored in payload
    key   = derive_key(master_password, salt)  # derived, never stored

    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(nonce, data, AAD)

    # Layout: [ salt (16) ][ nonce (12) ][ ciphertext (rest) ]
    return salt + nonce + ct

def decrypt(payload: bytes, master_password: str) -> str:
    salt       = payload[:SALT_SIZE]
    nonce      = payload[SALT_SIZE : SALT_SIZE + NONCE_SIZE]
    ciphertext = payload[SALT_SIZE + NONCE_SIZE:]

    key = derive_key(master_password, salt)

    aesgcm = AESGCM(key)
    decrypted = aesgcm.decrypt(nonce, ciphertext, AAD)
    return decrypted.decode()


#print(f"Decrypted Message: {decrypted_data.decode()}")