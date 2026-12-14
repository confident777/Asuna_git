#中国剩余定理
# from sqlmap.lib.core.readlineng import result
M = [5, 11, 17]
A = [2, 3, 5]

def exgcd(a, b):
    if b == 0:
        return a, 1, 0
    gcd, x1, y1 = exgcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return gcd, x, y

def Chinese_re(M, A):
    total_M = 1
    result = 0
    for i in M:
        total_M *= i
    for m, a in zip(M, A):
        _, y, _ = exgcd(total_M / m, m)
        result += a * (total_M/m) * y
    return result, total_M
result, m = Chinese_re(M,A)
print(result % m)
