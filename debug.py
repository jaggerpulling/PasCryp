from PIL import Image
from AESEncrypter import encrypt, decrypt
from ImageSteg import hide_bytes_in_image

with open("sample_20kb.txt", "r") as f:
    text = f.read()

# encrypt once, store reference
payload = encrypt(text)
hide_bytes_in_image(payload, "8.png", "test_output.png")

# extract
img = Image.open("test_output.png").convert('RGB')
pixels = list(img.getdata())

bits = []
for pixel in pixels:
    for channel in pixel:
        bits.append(channel & 1)

def bits_to_int(bit_list):
    result = 0
    for b in bit_list:
        result = (result << 1) | b
    return result

data_len = bits_to_int(bits[:32])
payload_bits = bits[32 : 32 + (data_len * 8)]
extracted = bytearray()
for i in range(0, len(payload_bits), 8):
    extracted.append(bits_to_int(payload_bits[i:i+8]))

# decrypt the same payload that went in
result = decrypt(bytes(extracted))
print(result[:200])