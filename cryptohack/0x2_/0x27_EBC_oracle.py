# import requests
#
# URL = "https://aes.cryptohack.org/ecb_oracle/encrypt/"
# block = 16
#
#
# def encrypt(pt: bytes) -> bytes:
#     r = requests.get(URL + pt.hex())
#     r.raise_for_status()
#     return bytes.fromhex(r.json()["ciphertext"])
#
#
# def decrypt() -> bytes:
#     flag = b""
#     for target_block in range(3):
#         for pad_len in range(block - 1, -1, -1):
#             payload = b'A' * pad_len
#             target = encrypt(payload)[target_block * block: (target_block+1) * block]
#
#             oracle = None
#
#             for i in range(256):
#                 test = encrypt(payload + flag + bytes([i]))[target_block * block: (target_block+1) * block]
#                 if test == target:
#                     oracle = bytes([i])
#                     break
#
#                 if oracle == b'}':
#                     flag += oracle
#                     break
#                 flag += oracle
#             print(flag)
#     return flag
#
# print(decrypt().decode())

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

URL = "https://aes.cryptohack.org/ecb_oracle/encrypt/"
BLOCK = 16
WORKERS = 32  # 并发线程数，可按网络情况调整

session = requests.Session()  # 复用 TCP 连接，减少握手开销

def encrypt(pt: bytes) -> bytes:
        r = session.get(URL + pt.hex(), timeout=10)
        r.raise_for_status()
        return bytes.fromhex(r.json()["ciphertext"])


def try_byte(args):
    """单个候选字节的爆破任务，返回 (候选字节, 密文块)。失败返回 (None, None)。"""
    i, pad, known, blk = args
    guess = pad + known + bytes([i])
    ct = encrypt(guess)[blk * BLOCK : (blk + 1) * BLOCK]
    return bytes([i]), ct


def decrypt(max_len: int = 64) -> bytes:
    """ECB byte-at-a-time 逐字节恢复 flag，每字节用线程池并行爆破。

    对齐原理：要猜 flag 的第 i 个字节（已知 flag[0..i-1]），构造前缀 pad，
    让「pad + 已恢复 flag」总长为 ``16*k - 1``，这样目标字节恰好落在某个
    块的最后一格。即 ``p = 15 - (i % 16)``。

    特殊处理：当 ``i % 16 == 15`` 时 p=0（空前缀），而本服务端拒绝空明文
    （空 hex 返回 404），此时改用 p=16（多垫一整块，块号顺延 1），效果等价
    且前缀非空。

    关键：baseline 只发送 ``pad``（不含已恢复 flag），guess 发送
    ``pad + flag + candidate``。两者在目标块内的前 15 格完全一致
    （pad 尾部 + 已恢复 flag），仅最后一格不同，从而比对出正确字节。
    """
    flag = b""
    for i in range(max_len):
        pad_len = BLOCK - 1 - (i % BLOCK)  # 15 - (i%16)
        if pad_len == 0:
            pad_len = BLOCK                 # 空前缀会被服务端 404，改垫一整块
        pad = b"A" * pad_len
        # 目标块号：candidate 位于第 (pad_len + i) 格，所在块 = (pad_len+i)//16
        blk = (pad_len + i) // BLOCK

        # baseline：只发 pad，目标块末位是 flag 的真实下一个字节
        try:
            target = encrypt(pad)[blk * BLOCK : (blk + 1) * BLOCK]
        except requests.RequestException:
            break  # 服务端不再响应，说明 flag 已恢复完毕

        found = None
        tasks = [(byte, pad, flag, blk) for byte in range(256)]
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(try_byte, t): t[0] for t in tasks}
            for fut in as_completed(futures):
                b, ct = fut.result()
                if b is not None and ct == target:
                    found = b
                    for f in futures:
                        f.cancel()
                    break

        if found is None:
            break
        flag += found
        print(flag.decode(errors='replace'))
        if found == b"}":
            break
    return flag


if __name__ == "__main__":
    print(decrypt().decode())
