# Quick script to generate a text file that is exactly 20 KB
file_size_kb = 90
bytes_needed = file_size_kb * 1024

# Create a repeating string pattern to fill the file
test_message = "yoyoyo mothafucka "
repeats = (bytes_needed // len(test_message)) + 1
payload_string = (test_message * repeats)[:bytes_needed]

# Write it out to a file
with open("sample_20kb.txt", "w") as f:
    f.write(payload_string)

print("Created 'sample_20kb.txt' successfully (20 KB).")