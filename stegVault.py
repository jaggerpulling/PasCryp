import hashlib
import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

#Globals
NONCE_SIZE = 12  # bytes
AAD = b"authenticated but unencrypted data"
SALT_SIZE  = 16


def encrypt_password(password):

    salt = os.urandom(16)  # Generate a random 16-byte salt
    # High iteration count to slow down brute force

    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=16, salt=salt, iterations=600000)
    return salt + kdf.derive(password.encode())


def encrypt(message: str, password: str) -> bytes:
    if isinstance(message, str):
        data = message.encode()
    else:
        data = message

    nonce = os.urandom(NONCE_SIZE)  # random, stored in payload

    #AESGCM object loaded with password
    aesgcm = AESGCM(password)
    ct = aesgcm.encrypt(nonce, data, AAD)

    # Layout: [ salt (16) ][ nonce (12) ][ ciphertext (rest) ]
    return nonce + ct

def decrypt(payload: bytes, password: str) -> str:
    salt       = payload[:SALT_SIZE]
    nonce      = payload[SALT_SIZE : SALT_SIZE + NONCE_SIZE]
    ciphertext = payload[SALT_SIZE + NONCE_SIZE:]

    #AESGCM object loaded with password
    aesgcm = AESGCM(password)
    decrypted = aesgcm.decrypt(nonce, ciphertext, AAD)
    return decrypted.decode()

def hide_bytes_in_image(encrypted_bytes: bytes, cover_image_path: str, output_image_path: str):
    # 1. Prepend the length of the data (4 bytes) so the decoder knows when to stop
    data_len = len(encrypted_bytes)
    payload = data_len.to_bytes(4, byteorder='big') + encrypted_bytes

    # 2. Convert payload bytes into a sequence of bits (0s and 1s)
    payload_bits = []
    for byte in payload:
        for i in range(8):
            payload_bits.append((byte >> (7 - i)) & 1)

    # 3. Open image and load pixels
    img = Image.open(cover_image_path).convert('RGB')
    pixels = list(img.getdata())
    
    if len(payload_bits) > len(pixels) * 3:
        raise ValueError("The encrypted payload is too large for this image size!")

    bit_index = 0
    modified_pixels = []
    
    # 4. Inject bits into the LSB of each color channel
    for pixel in pixels:
        r, g, b = pixel
        channels = [r, g, b]
        
        for i in range(3):
            if bit_index < len(payload_bits):
                # Clear the existing LSB and flip it to our payload bit
                channels[i] = (channels[i] & ~1) | payload_bits[bit_index]
                bit_index += 1
                
        modified_pixels.append(tuple(channels))

    # 5. Save as a lossless PNG
    new_img = Image.new(img.mode, img.size)
    new_img.putdata(modified_pixels)
    new_img.save(output_image_path, "PNG")
    print(f"Payload successfully hidden in {output_image_path}")