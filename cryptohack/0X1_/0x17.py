import re

with open(r"C:\Users\admin\Downloads\output_479698cde19aaa05d9e9dfca460f5443.txt", encoding="utf-8") as f:
    text = f.read()

p = int(re.search(r"p = (\d+)", text).group(1))
ints = list(map(int, re.search(r"ints = \[(.*?)\]", text, re.S).group(1).split(",")))

assert p % 4 == 3, "p 应满足 p ≡ 3 (mod 4)"

for a in ints:
    if pow(a, (p - 1) // 2, p) == 1:
        print(a)
        r = pow(a, (p + 1) // 4, p)   # p ≡ 3 mod 4 时的平方根
        assert r * r % p == a % p     # 验证
        print("flag =", max(r, p - r))  # 两个根 r 和 p-r，取较大者
        break



