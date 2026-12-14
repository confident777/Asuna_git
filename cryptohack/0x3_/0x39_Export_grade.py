import socket
import json
import re
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from sympy.ntheory.residue_ntheory import discrete_log

HOST, PORT = "socket.cryptohack.org", 13379


def send_json(sock, obj):
    sock.send((json.dumps(obj) + "\n").encode())


def main():
    s = socket.socket()
    s.settimeout(10)
    s.connect((HOST, PORT))

    # 状态变量
    p = g = A = B = None
    iv = ct = None
    flag_msg = None
    sent_supported = False
    sent_chosen = False
    sent_alice = False
    sent_bob = False

    buffer = b""

    while True:
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            if flag_msg is not None:
                break
            if chunk := b"":
                pass
            continue
        if chunk == b"":
            break
        buffer += chunk

        pattern = re.compile(rb"Intercepted from (\w+): (\{[^{}]*\})")
        for m in pattern.finditer(buffer):
            who = m.group(1).decode()
            msg = json.loads(m.group(2).decode())

            print(f"[{who}] {json.dumps(msg)}")

            if "supported" in msg:

                send_json(s, {"supported": ["DH64"]})
                sent_supported = True
            elif "chosen" in msg:
                send_json(s, msg)
                sent_chosen = True
            elif "error" in msg:
                print("服务端报错:", msg)
            elif "p" in msg and "g" in msg and "A" in msg:
                p, g, A = int(msg["p"], 16), int(msg["g"], 16), int(msg["A"], 16)
                send_json(s, msg)
                sent_alice = True
            elif "B" in msg:
                B = int(msg["B"], 16)
                send_json(s, msg)
                sent_bob = True
            elif "iv" in msg and "encrypted_flag" in msg:
                iv = bytes.fromhex(msg["iv"])
                ct = bytes.fromhex(msg["encrypted_flag"])
                flag_msg = msg
                break

        last_end = 0
        for m in pattern.finditer(buffer):
            last_end = m.end()
        if last_end:
            buffer = buffer[last_end:]

        if flag_msg is not None:
            break

    print(f"p = {p} ({p.bit_length()} bit)")
    print(f"g = {g}")
    print(f"A = {A} ({A.bit_length()} bit)")
    print(f"B = {B} ({B.bit_length()} bit)")

    b = discrete_log(p, B, g)
    shared = pow(A, b, p)
    print(f"b = {b}")
    print(f"s = {shared}")

    key = hashlib.sha1(str(shared).encode("ascii")).digest()[:16]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = cipher.decrypt(ct)

    def is_pkcs7_padded(msg):
        pad = msg[-1]
        return 1 <= pad <= 16 and msg[-pad:] == bytes([pad]) * pad

    if is_pkcs7_padded(plaintext):
        flag = unpad(plaintext, 16)
    else:
        flag = plaintext
    print(flag.decode())

if __name__ == "__main__":
    main()
