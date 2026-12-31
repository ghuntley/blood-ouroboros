D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


# 12-byte ASCII FOS-X bootstrap header (all bytes in 0x01..0x4F, no 0x00 or 0x0A):
# 4F 0C       mem = 12 (end of header; 1-indexed bytes start at 13)
# 0E          mem++ (loop start at ip=2)
# 41 04       push len(prog) + 1
# 0C          push mem
# 11 23       if mem < len(prog) + 1, skip Exit (0x23)
# 43 19       push prog[mem] (1-indexed), output as char
# 01 2E       push 1, absolute jump to ip=1 (next step ip=2)
_BOOTSTRAP = bytes([
    0x4F, 0x0C,
    0x0E,
    0x41, 0x04,
    0x0C,
    0x11, 0x23,
    0x43, 0x19,
    0x01, 0x2E,
]).decode('ascii')


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = _BOOTSTRAP + left + D + right
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'fosx78060': [
        'FOS-X',
        'Bytecode stack/queue/mem register ISA (00..50 opcodes, self-reading 41/43, jumps 13/2E, self-modifying 1D/1E) / QuickJS WASI',
    ],
}

wrap = {'fosx78060': emit}

# Self-modifying + div/mod test program:
# 0..5: 4F 03 0C 4F 0A 0C -> stack [3, 10]
# 6..7: 3D 17 -> 10 / 3 = 3, output '3'
# 8..15: 4F 03 0C 4F 0A 0C 3F 17 -> 10 % 3 = 1, output '1'
# 16..26: 4F 4B 0C 4F 1F 0C 1D 4F 20 43 19 -> set prog[31]=75 ('K'), read 1-indexed prog[32], output 'K'
# 27: 23 -> exit
# 28..30: 00 00 00 (padding) -> wait, let's place target at index 28 (0x1C), 1-indexed 29 (0x1D)!
_SELFMOD_PROG = bytes([
    0x4F, 0x03, 0x0C, 0x4F, 0x0A, 0x0C, 0x3D, 0x17,
    0x4F, 0x03, 0x0C, 0x4F, 0x0A, 0x0C, 0x3F, 0x17,
    0x4F, 0x4B, 0x0C, 0x4F, 0x1C, 0x0C, 0x1D,
    0x4F, 0x1D, 0x43, 0x19, 0x23,
    0x00,
]).decode('ascii')

tests = {
    'fosx78060': [
        (
            # Official "hello" example from FOS-X specification
            bytes.fromhex('68656C6C6F030E43190E43190E43190E43190E4319').decode('ascii'),
            'hello',
        ),
        (
            # Stack arithmetic + queue operations + decimal/char output
            bytes([
                0x01, 0x04, 0x04, 0x06, 0x0A, 0x0D, 0x07, 0x02,
                0x3A, 0x09, 0x18, 0x4F, 0x21, 0x0C, 0x19, 0x23,
            ]).decode('ascii'),
            '81!',
        ),
        (
            # Loop with conditional skip (0x11) and absolute jump (0x2E) printing 'ABCDE'
            bytes([
                0x4F, 0x46, 0x0C, 0x4F, 0x40,
                0x0E, 0x34, 0x0C, 0x11, 0x23,
                0x0C, 0x19, 0x01, 0x04, 0x04, 0x04, 0x2E,
            ]).decode('ascii'),
            'ABCDE',
        ),
        (
            # Division, modulo, and runtime self-modifying bytecode (0x1D)
            _SELFMOD_PROG,
            '31K',
        ),
    ],
}

bad = {
    # Division by zero: push 0 (0x01 0x05), push 1 (0x01), divide Top/2nd (0x3D)
    'fosx78060': bytes([0x01, 0x05, 0x01, 0x3D]).decode('ascii'),
}


def register(reg):
    reg(
        'fosx78060',
        'qjs',
        ['--std', '--script', '/tools/exp78060a_fosx78060.js'],
        tests['fosx78060'],
        'esolangs.org/wiki/FOS-X',
    )
