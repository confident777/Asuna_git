# cipher = b'73626960647f6b206821204f21254f7d694f7624662065622127234f726927756d'
#
# def xor(a, b):
#     output = bytearray()
#     for x in range(len(a)):
#         output.append(a[x] ^ b)
#     return bytes(output)
#
# for x in range(26):
#     plain_text = ""
#     b = chr(97 + x)
#     plain_text += xor(bytes.hex(cipher), bytes.hex(b))
#
# print(bytes.fromhex(plain_text))

cipher = b'73626960647f6b206821204f21254f7d694f7624662065622127234f726927756d'

cipher_bytes = bytes.fromhex(cipher.decode())

def xor(a, key):
    output = bytearray()
    for byte in a:
        output.append(byte ^ key)
    return bytes(output)


for key in range(256):
    result = xor(cipher_bytes, key)
    if result.startswith(b"crypto"):
        print(result.decode())


