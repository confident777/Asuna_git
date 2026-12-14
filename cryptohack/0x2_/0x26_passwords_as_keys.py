from Crypto.Cipher import AES
import hashlib
import requests

# 取 FLAG 密文
resp = requests.get("https://aes.cryptohack.org/passwords_as_keys/encrypt_flag/")
ciphertext = bytes.fromhex(resp.json()["ciphertext"])

with open("words.txt", "r", encoding="utf-8", errors="ignore") as f:
    words = [w.strip() for w in f if w.strip()]

# 逐个单词试 MD5(key)
for word in words:
    key = hashlib.md5(word.encode()).digest()   # 16 字节 AES-128 密钥
    cipher = AES.new(key, AES.MODE_ECB)
    try:
        plain = cipher.decrypt(ciphertext)
    except ValueError:
        continue
    # FLAG 一般以 crypto{  flag{ 开头
    if b"crypto{" in plain or b"flag{" in plain:
        print(word)
        print(plain.decode())
        break
else:
    print("fail")
