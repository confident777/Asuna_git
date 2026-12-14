from Crypto.Util.number import *
#
# cipher = 11515195063862318899931685488813747395775516287289682636499965282714637259206269
#
# print(long_to_bytes(cipher).decode())

pre = "lable"
num = 13

def xor(s, key):
    result = ""
    for char in s:
        xor_char = chr(ord(char) ^ key)
        result += xor_char
    return result
a = xor(pre, num)
print(a)