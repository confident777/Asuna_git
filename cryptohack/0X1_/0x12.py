def gcd(a, b):  # maybe will be useful later
    if a < b:  # check and inevert a b, if a<b
        a, b = b, a
    while b != 0:
        a, b = b, a % b
    return a

p = 26513
q = 32321
print(gcd(p, q))

def exgcd(a, b):
    if b == 0:
        return a, 1, 0
    gcd, x1, y1 = exgcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return gcd, x, y
u = exgcd(p, q)[1]
v = (gcd(p, q) - p*u) // q
print(u)
print(v)
