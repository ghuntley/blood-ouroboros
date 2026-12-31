import json

D = '__INSERT_TABLE__'
K = 'numble80042'


class Source(str):
    pass


def _zz(n):
    return (2 * n) if n >= 0 else ((-2 * n) - 1)


def _build_header_and_lut():
    # Initialize variables -1 .. -64 to values 64 .. 127 using only ASCII bytes (0..127)
    # var[-1] = 32 + 32 = 64
    hdr = ['\x00\x01\x01\x00' + chr(_zz(32)) + '\x00' + chr(_zz(32))]
    # var[-k] = var[-1] + (k - 1) = 63 + k for k = 2..64 (values 65..127)
    for k in range(2, 65):
        hdr.append('\x00' + chr(_zz(-k)) + '\x01\x00\x01\x00' + chr(_zz(k - 1)))
    header = ''.join(hdr)

    lut = []
    for b in range(128):
        if b < 64:
            lut.append('\x02\x00' + chr(_zz(b)))
        else:
            # b = 64..127 -> var -(b - 63) in -1..-64
            lut.append('\x02\x00' + chr(_zz(-(b - 63))))
    return header, lut


_HEADER, _LUT = _build_header_and_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_numble(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _HEADER + dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@NUMBLE_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const lut = {lut_json};\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) parts.push(lut[d.charCodeAt(i)]);\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        "d = '__INSERT_TABLE__'\n"
        f'lut = {lut_json}\n'
        "enc = ''.join(lut[ord(c)] for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


def _out_const(n):
    if n < 64:
        return '\x02\x00' + chr(_zz(n))
    a = 63
    b = n - 63
    return '\x02\x01\x00' + chr(_zz(a)) + '\x00' + chr(_zz(b))


def _set_const(var_idx, val):
    if -64 <= val <= 63:
        return '\x00' + chr(_zz(var_idx)) + '\x00' + chr(_zz(val))
    a = 63
    b = val - 63
    return '\x00' + chr(_zz(var_idx)) + '\x01\x00' + chr(_zz(a)) + '\x00' + chr(_zz(b))


labels = {
    K: ['Numble', 'Binary ZigZag-varint imperative bytecode language (set/input/output/label/if/goto and +,-,*,/ expressions) / QuickJS'],
}

wrap = {K: emit_numble}

bad = {
    K: [
        '\x06',
        '\x02\x00',
        '\x02\x04\x00\x02\x00\x00',
    ]
}


def register(reg):
    # Test 1: Emit "Hi!\n" using expressions and constants
    p1 = ''.join(_out_const(ord(c)) for c in 'Hi!\n')

    # Test 2: Loop computing sum(1..5) = 15 using set(00), label(03), if<(04,00), goto(05), arithmetic(01,04), output(02)
    # Use negative variable IDs (-1..-5) so 1..15 don't collide with var names!
    # var -1 = sum (0), var -2 = i (1), var -3 = 10, var -4 = 48 ('0'), var -5 = 1
    p2 = (
        _set_const(-1, 0)
        + _set_const(-2, 1)
        + _set_const(-3, 10)
        + _set_const(-4, 48)
        + '\x03\x00' + chr(_zz(1))  # label 1
        + '\x00' + chr(_zz(-1)) + '\x01\x00' + chr(_zz(-1)) + '\x00' + chr(_zz(-2))  # sum = sum + i
        + '\x00' + chr(_zz(-2)) + '\x01\x00' + chr(_zz(-2)) + '\x00' + chr(_zz(1))   # i = i + 1
        + '\x04\x00\x00' + chr(_zz(-2)) + '\x00' + chr(_zz(6))  # if i < 6:
        + '\x05\x00' + chr(_zz(1))  # goto label 1
        # print (sum // 10) + '0', then (sum - (sum//10)*10) + '0', then '\n'
        + '\x02\x01\x04\x00' + chr(_zz(-1)) + '\x00' + chr(_zz(-3)) + '\x00' + chr(_zz(-4))
        + '\x00' + chr(_zz(-5)) + '\x03\x04\x00' + chr(_zz(-1)) + '\x00' + chr(_zz(-3)) + '\x00' + chr(_zz(-3))
        + '\x02\x01\x02\x00' + chr(_zz(-1)) + '\x00' + chr(_zz(-5)) + '\x00' + chr(_zz(-4))
        + _out_const(10)
    )

    # Test 3: Input (01 -> 256 on EOF), recursive get_var chain, forward goto (05) skipping output
    # var -1 <- input (256); var -4 <- 63 + 1 = 64; q = var(-1) // var(-4) = 4
    # var -2 = -3; var -3 = 65 ('A'); output var(-2) -> 'A'
    # if q == 4: goto label 9 (forward jump skipping 'Z')
    # output 'Z'
    # label 9
    # output (var(-1) // var(-4)) + 48 -> '4'
    p3 = (
        '\x01' + chr(_zz(-1))
        + _set_const(-4, 64)
        + _set_const(-2, -3)
        + _set_const(-3, 65)
        + _set_const(-5, 48)
        + '\x02\x00' + chr(_zz(-2))
        + '\x04\x01\x04\x00' + chr(_zz(-1)) + '\x00' + chr(_zz(-4)) + '\x00' + chr(_zz(4))
        + '\x05\x00' + chr(_zz(9))
        + _out_const(ord('Z'))
        + '\x03\x00' + chr(_zz(9))
        + '\x02\x01\x04\x00' + chr(_zz(-1)) + '\x00' + chr(_zz(-4)) + '\x00' + chr(_zz(-5))
        + _out_const(10)
    )

    tests = [
        (p1, 'Hi!\n'),
        (p2, '15\n'),
        (p3, 'A4\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80042a_numble.js'], tests, 'https://esolangs.org/wiki/Numble')
