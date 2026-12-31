D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_linen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Linen wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'linen83011')


def emit_firmion(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'section main {\n'
        '    print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '}\n'
        'output main;\n'
    )
    return _make_source(raw, prog, 'firmion83011')


wrap = {
    'linen83011': emit_linen,
    'firmion83011': emit_firmion,
}


# --- Positive controls & negative checks ---

_LINEN_CTRL_1 = """\
let x: int = 10;
let y: int = 20;

func add(a: int, b: int) -> int {
    return a + b;
}

func fact(n: int) -> int {
    if n <= 1 {
        return 1;
    }
    return n * fact(n - 1);
}

print(add(x, y));
print(fact(5));
"""

_LINEN_CTRL_2 = """\
let x: int = 7;

func outer(base: int) -> int {
    let scale: int = 3;
    func inner(delta: int) -> int {
        return base * scale + delta;
    }
    {
        let x: int = 99;
        print(x);
    }
    return inner(5);
}

let res: int = outer(4);
if res > 20 and !(x == 0) {
    print(res);
} else if res == 17 && x == 7 {
    print("ok:" + string(res));
} else {
    print("bad");
}
print(x);
"""

_LINEN_CTRL_3 = """\
let total: int = 0;
for i in range(1, 8) {
    if i % 2 == 0 {
        continue;
    }
    if i > 6 {
        break;
    }
    total = total + i;
}
print(total);

let acc: string = "";
for ch in "ab" {
    acc = acc + ch + "-";
}
print(acc);

let k: int = 3;
while k > 0 {
    print(k);
    k = k - 1;
}
"""

_LINEN_CTRL_4 = """\
let a: int = int("42");
let b: float = float("2.5");
let ok: bool = bool(1) || false;
let s: string = string(a) + ":" + string(b * 2.0) + ":" + string(not !ok);
print(s);
"""

_FIRMION_CTRL_1 = """\
/* Nested sections, wrs, sizeof, and assert */
section foo {
    wrs "I'm foo\\n";
}

section bar {
    wrs "I'm bar\\n";
    wr foo;
}

section final {
    wr bar;
    wr32 0x12345678;
    assert sizeof(final) == 20;
    print "bytes=", sizeof(final), "\\n";
}

output final;
"""

_FIRMION_CTRL_2 = """\
const HDR_MAGIC = 0xE9;
const ALIGN_SZ = 16;

region FLASH {
    addr = 0x8000;
    size = 1K;
    default_pad_byte = 0xAA;
}

section head {
    wr8 HDR_MAGIC;
    wr8 2;
    wr16 sizeof(payload);
}

section payload {
    wrs "OK";
    align ALIGN_SZ;
}

section image in FLASH {
    wr head;
    wr payload;
    print "off=", file_offset(payload), ",sz=", sizeof(image), "\\n";
}

assert sizeof(FLASH) == 1024;
output image;
"""

_FIRMION_CTRL_3 = """\
const ENABLE_EXTRA = 1;

print "Start!\\n";

section A {
    wrs "AA";
    print "A1\\n";
}

section B {
    wr A;
    if ENABLE_EXTRA {
        print "B1\\n";
    } else {
        print "B0\\n";
    }
}

print "Top1\\n";
output B;
print "Finish!\\n";
"""

_FIRMION_CTRL_4 = """\
// Scoped address and pad_sec_offset verification
section child {
    set_addr 0xF000;
    wrs "C";
    assert addr() == 0xF001;
}

section parent {
    set_addr 0x8000;
    wr8 0x55, 4;
    wr child;
    assert addr() == 0x8005;
    pad_sec_offset(8);
    assert sec_offset() == 8;
    print "parent=", sizeof(parent), ",addr=", addr(parent), "\\n";
}

output parent;
"""


SPECS = {
    'linen83011': (
        'CS390---Linen-Language-Interpreter',
        'Linen statically-typed imperative language (let x: type, func -> type, closures, if/else, while, for-in range/string, break/continue, print) / CPython WASI',
        'https://github.com/MelWeh/CS390---Linen-Language-Interpreter',
        [
            (_LINEN_CTRL_1, '30\n120\n'),
            (_LINEN_CTRL_2, '99\nok:17\n7\n'),
            (_LINEN_CTRL_3, '9\na-b-\n3\n2\n1\n'),
            (_LINEN_CTRL_4, '42:5.0:true\n'),
        ],
        [
            '// comments are a lexical error in Linen\nprint(1);\n',
            'let x: int = "wrong";\nprint(x);\n',
            'func bad_ret(a: int) -> int {\n    return "not_int";\n}\nprint(bad_ret(1));\n',
        ],
    ),
    'firmion83011': (
        'firmion',
        'Firmion declarative firmware-image DSL (region/section/output, wrs/wr/wr8..64, align, set_addr, pad_sec_offset, sizeof/file_offset, assert/print) / CPython WASI',
        'https://github.com/steveking-gh/firmion',
        [
            (_FIRMION_CTRL_1, 'bytes=20\n'),
            (_FIRMION_CTRL_2, 'off=4,sz=16\n'),
            (_FIRMION_CTRL_3, 'Start!\nTop1\nA1\nB1\nFinish!\n'),
            (_FIRMION_CTRL_4, 'parent=8,addr=32776\n'),
        ],
        [
            'section main { wrs "hi"; assert sizeof(main) == 99; }\noutput main;\n',
            'section main { print "missing output\\n"; }\n',
            'section main { wrs "abcd"; pad_sec_offset(2); }\noutput main;\n',
            'region R { addr = 0x1000; size = 4; }\nsection s in R { wrs "overflow"; }\noutput s;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83011a.py', k], tests, ref)
