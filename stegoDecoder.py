from PIL import Image
from AESEncrypter import decrypt

def decrypt_message_from_image(stego_image_path: str) -> str:
    img = Image.open(stego_image_path).convert('RGB')
    pixels = list(img.getdata())

    # 1. Pull all LSBs out of every pixel's RGB channels
    bits = []
    for pixel in pixels:
        for channel in pixel:
            bits.append(channel & 1)

    # 2. Helper to convert bits to integer
    def bits_to_int(bit_list):
        result = 0
        for b in bit_list:
            result = (result << 1) | b
        return result

    # 3. First 32 bits = payload length header
    data_len = bits_to_int(bits[:32])

    # 4. Grab exactly that many bytes worth of bits
    payload_bits = bits[32 : 32 + (data_len * 8)]

    # 5. Reconstruct bytes
    payload = bytearray()
    for i in range(0, len(payload_bits), 8):
        payload.append(bits_to_int(payload_bits[i:i+8]))

    # 6. Decrypt and return
    return decrypt(bytes(payload))


# --- Usage ---
message = decrypt_message_from_image("test_output.png")
print(message)
