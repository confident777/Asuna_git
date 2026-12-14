import requests

BASE = "https://aes.cryptohack.org/ecbcbcwtf/"


def get_flag_ciphertext() -> bytes:
    r = requests.get(BASE + "encrypt_flag/")
    return bytes.fromhex(r.json()["ciphertext"])


def ecb_decrypt(block: bytes) -> bytes:
    r = requests.get(BASE + f"decrypt/{block.hex()}/")
    return bytes.fromhex(r.json()["plaintext"])


ct = get_flag_ciphertext()

# 按 16 字节切块：第一块是 IV，其余是 CBC 密文块
chunks = [ct[i:i + 16] for i in range(0, len(ct), 16)]
iv, blocks = chunks[0], chunks[1:]

prev = iv
plaintext = b""

for c in blocks:
    d = ecb_decrypt(c)                      # ECB 预言机给出 D_K(C)
    p = bytes(a ^ b for a, b in zip(d, prev))  # CBC 解密：再按位 XOR 前一块
    plaintext += p
    prev = c

print(plaintext.decode())
