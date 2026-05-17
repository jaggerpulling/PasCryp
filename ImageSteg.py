from PIL import Image

from AESEncrypter import encrypt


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


def generate_modification_map(original_path: str, stego_path: str, map_output_path: str):
    """
    Compares the original and stego image pixel by pixel.
    Generates a visual map highlighting exactly which pixels were modified.
    """
    img_orig = Image.open(original_path).convert('RGB')
    img_stego = Image.open(stego_path).convert('RGB')
    
    pixels_orig = list(img_orig.getdata())
    pixels_stego = list(img_stego.getdata())
    
    if len(pixels_orig) != len(pixels_stego):
        raise ValueError("Images must be the exact same dimensions to compare!")
        
    map_pixels = []
    modified_count = 0
    
    for p_orig, p_stego in zip(pixels_orig, pixels_stego):
        # If any of the RGB values changed, this pixel was modified
        if p_orig != p_stego:
            # Paint it bright Cyan so it pops out
            map_pixels.append((0, 255, 255)) 
            modified_count += 1
        else:
            # Unchanged pixels stay pitch black
            map_pixels.append((0, 0, 0))
            
    # Create and save the visualization image
    map_img = Image.new(img_orig.mode, img_orig.size)
    map_img.putdata(map_pixels)
    map_img.save(map_output_path, "PNG")
    
    # Print out some cool stats in the console too
    total_pixels = len(pixels_orig)
    percentage = (modified_count / total_pixels) * 100
    print(f"--- Visual Map Generated ---")
    print(f"Saved map to: {map_output_path}")
    print(f"Total Pixels: {total_pixels}")
    print(f"Modified Pixels: {modified_count} ({percentage:.2f}% of the image)")

# --- How to run it in your test pipeline ---
# hide_bytes_in_image(secret, "input.png", "test_output.png")
# generate_modification_map("input.png", "test_output.png", "changes_map.png")

# --- Example Usage ---
# my_ciphertext = b'...' (your AES-GCM output)
# hide_bytes_in_image(my_ciphertext, "input.png", "stego_output.png")


#FIRST PART ENCRYPT IMAGE
my_ciphertext = b'yoyooyo mothafucka'

file_type = "txt"

if file_type == "string":
    print('hi')
elif file_type == "txt":
    with open("sample_20kb.txt", "r") as f:
         my_file_text = f.read()


secret = encrypt(my_file_text)
hide_bytes_in_image(secret,"8.png","test_output.png")

#SECOND PART SEE CHANGES
generate_modification_map("8.png", "test_output.png","changes_map.png" )