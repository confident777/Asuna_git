import requests

URL_get_cookie = "https://aes.cryptohack.org/flipping_cookie/get_cookie/"
URL_check_admin = "https://aes.cryptohack.org/flipping_cookie/check_admin/"


def get_cookie() -> bytes:
    r = requests.get(URL_get_cookie)
    return bytes.fromhex(r.json()["cookie"])


def get_flag(cookie: bytes, iv: bytes) -> str:
    url = URL_check_admin + cookie.hex() + "/" + iv.hex() + "/"
    r = requests.get(url)
    re = r.json()
    if "flag" in re:
        return re["flag"]
    return re["error"]


def flipping_cookie():
    ori_cookie = get_cookie()
    ori_iv = ori_cookie[:16]
    ciphertext = ori_cookie[16:]

    orig_plain = b"admin=False;expi"
    target_plain = b"admin=True;;expi"

    new_iv = bytes(a ^ b ^ c for a, b, c in zip(ori_iv, orig_plain, target_plain))

    return get_flag(ciphertext, new_iv)

print(flipping_cookie())
