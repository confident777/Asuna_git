#  gcd(a, b)
import math

a=66528
b=52920

print(math.gcd(a, b))



def gcd(a, b):  # maybe will be useful later
    if a < b:  # check and inevert a b, if a<b
        a, b = b, a
    while b != 0:
        a, b = b, a % b
    return a

print(gcd(66528, 52920))