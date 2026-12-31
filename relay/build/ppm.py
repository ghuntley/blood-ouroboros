import sys


def piet(s):
    w = sum(s) + len(s) + 4
    r = bytearray(b"P6\n%d 3\n255\n" % w)
    col = [
        bytes.fromhex(x) for x in "ffc0c0 ffffc0 c0ffc0 c0ffff c0c0ff ffc0ff".split()
    ]
    for i, b in enumerate(s):
        r += col[-i % 6] * b + bytes([255 if x == 255 else 0 for x in col[-i % 6]])
    z = col[-len(s) % 6]
    r += z * 4 + bytes(3 * (w - 1)) + z + bytes(3 * (w - 6)) + z * 6
    return r


if __name__ == "__main__":
    sys.stdout.buffer.write(piet(sys.argv[1].encode()))
