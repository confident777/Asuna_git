mod_1 = 6
mod_2 = 17
num_1 = 11
num_2 = 8146798528947

def c0_mod(a, b):
    while a >= b:
        a -= a//b *b
    return a
print(c0_mod(num_1, mod_1))
print(c0_mod(num_2, mod_2))