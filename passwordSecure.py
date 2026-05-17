import hashlib
import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

# Parameters
password = b"my_secure_password"
salt = os.urandom(16)  # Generate a random 16-byte salt
iterations = 600000    # High iteration count to slow down brute force
hash_name = 'sha256'   # The HMAC hash algorithm

kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=16, salt=salt, iterations=600000)
key = kdf.derive(password.encode())

print(f"Salt: {salt.hex()}")
print(f"Derived Key: {key.hex()}")