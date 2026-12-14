import os

import requests

URL = "https://aes.cryptohack.org/bean_counter/encrypt/"
out_PNG = r"C:\Users\admin\PycharmProjects\PythonProject\cryptohack\0x2_\bean_counter.png"
PNG_header = bytes.fromhex("89504e470d0a1a0a0000000d49484452")

def get_encrypt():
    r = requests.get(URL)
    return bytes.fromhex(r.json()["encrypted"])

def decrypt():
    cipher_text = get_encrypt()

    key_stream = bytes(a ^ b for a, b in zip(cipher_text[:16], PNG_header))
    plaintext = bytes(c ^ key_stream[i % 16] for i, c in enumerate(cipher_text))

    os.makedirs(os.path.dirname(out_PNG), exist_ok=True)
    with open(out_PNG, "wb") as f:
        f.write(plaintext)

if __name__ == "__main__":
    decrypt()


