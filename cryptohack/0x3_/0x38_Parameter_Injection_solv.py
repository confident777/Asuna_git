# -*- coding: utf-8 -*-
# 0x38 Parameter Injection —— DH 参数注入（中间人）
#
# 协议（socket.cryptohack.org:13371）：
#   轮1 服务端 -> 我们: Intercepted from Alice: {p,g,A}   提示 Send to Bob
#   轮2 服务端 -> 我们: Intercepted from Bob:   {B}        提示 Send to Alice
#   轮3 服务端 -> 我们: Intercepted from Alice: {iv, encrypted_flag}
#
# 攻击：Alice 用轮2收到的 B 计算共享密钥 K = B^a mod p。
#       在 Send to Alice 时把 B 注入为恒等元 1，则 K = 1^a = 1，
#       无需知道离散对数 / Alice 私钥 a。
#       最后用 0x37 的派生方式（SHA1(str(K))[:16] 作 AES-128-CBC key）解密。

import socket
import json
import re
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

HOST, PORT = "socket.cryptohack.org", 13371


def recv_until(s, markers, timeout=10):
    s.settimeout(timeout)
    buf = b""
    while not any(m in buf for m in markers):
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
    return buf


def extract_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else None


def decrypt_flag(shared_secret: int, iv: str, ciphertext: str) -> str:
    # 与 0x37_decrypt.py 完全一致的密钥派生
    sha1 = hashlib.sha1()
    sha1.update(str(shared_secret).encode("ascii"))
    key = sha1.digest()[:16]
    cipher = AES.new(key, AES.MODE_CBC, bytes.fromhex(iv))
    plaintext = cipher.decrypt(bytes.fromhex(ciphertext))
    try:
        return unpad(plaintext, 16).decode("ascii")
    except ValueError:
        return plaintext.decode("ascii", errors="replace")


def run(inject_B: str):
    s = socket.create_connection((HOST, PORT), timeout=10)

    # 轮1：原样把 Alice 的参数转发给 Bob（不注入 A，保证 Bob 正常生成 B）
    buf = recv_until(s, [b"Send to Bob:"])
    alice = extract_json(buf.decode(errors="replace"))
    print("[1] Alice:", alice)
    s.sendall(json.dumps(alice).encode() + b"\n")

    # 轮2：收到 Bob 的 B，注入后发给 Alice
    buf = recv_until(s, [b"Send to Alice:"])
    bob = extract_json(buf.decode(errors="replace"))
    print("[2] Bob:", bob)
    to_alice = {"p": alice["p"], "g": alice["g"], "B": inject_B}
    print("[2] inject to Alice:", to_alice)
    s.sendall(json.dumps(to_alice).encode() + b"\n")

    # 轮3：读取 Alice 加密的 flag
    rest = recv_until(s, [b"__NEVER__"], timeout=8)
    print("[3] server final:", rest.decode(errors="replace"))
    s.close()

    data = extract_json(rest.decode(errors="replace"))
    if not data or "encrypted_flag" not in data:
        print("!! 未拿到密文，注入值可能被服务端拒绝")
        return None

    p_int = int(alice["p"], 16)
    # B=1 -> K=1；兜底尝试 0 与 p-1（-1）
    for secret in (1, 0, p_int - 1):
        try:
            pt = decrypt_flag(secret, data["iv"], data["encrypted_flag"])
            print(f"[*] try shared_secret = {secret} -> {pt!r}")
            if "crypto{" in pt:
                return pt
        except Exception as e:
            print(f"[*] shared_secret = {secret} 解密失败: {e}")
    return None


if __name__ == "__main__":
    flag = run("0x01")   # 注入 B = 1
    print("\n===== FLAG =====")
    print(flag)
