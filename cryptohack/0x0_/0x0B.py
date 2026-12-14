# cipher_hex = '0e0b213f26041e480b26217f27342e175d0e070a3c5b103e2526217f27342e175d0e077e263451150104'
#
# cipher = bytes.fromhex(cipher_hex)
#
# key = ''.join(i ^ ord(j) for i, j in zip(cipher[:6], 'crypto'))
# print(''.join(chr(c ^ key) for c in cipher))

cipher_hex = '0e0b213f26041e480b26217f27342e175d0e070a3c5b103e2526217f27342e175d0e077e263451150104'
cipher = bytes.fromhex(cipher_hex)

known = b'crypto{'
key_part = bytes(c ^ p for c, p in zip(cipher[:7], known))
print('密钥片段:', key_part)


key = b'myXORkey'
plain = bytes(c ^ key[i % len(key)] for i, c in enumerate(cipher))
print('解密结果:', plain.decode())



