import requests

base_url = "https://aes.cryptohack.org/symmetry/"

def encrypt_OFB(plaintext, iv) -> bytes:
    r = requests.get(base_url + "encrypt/" + plaintext + '/' + iv + '/')
    if "ciphertext" in r.json():
        return bytes.fromhex(r.json()["ciphertext"])
    return r.json()["error"]

def encrypt_flag() -> bytes:
    r = requests.get(base_url + "encrypt_flag/")
    return r.json()["ciphertext"]

cipher = encrypt_flag()
iv = cipher[:32]           #iv -> hex
ciphertext = cipher[32:]   #ciphertext -> hex

print(encrypt_OFB(ciphertext, iv).decode())


