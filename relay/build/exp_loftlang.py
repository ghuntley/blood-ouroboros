import json

D = '__INSERT_TABLE__'
K = 'loftlang'
ROW_WORDS = 16
ROW_BYTES = ROW_WORDS * 4


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _header():
    cols = ', '.join(f'w{i}: u' for i in range(ROW_WORDS))
    return f'kind Out @World (n: u in 1..{ROW_BYTES}, {cols}) {{}}\nbuild {{\n'


def encode_emits(data: bytes) -> str:
    """Pack raw bytes into unmodified Loft `emit Out(n: ..., w0..w15)` statements."""
    lines = []
    n_total = len(data)
    for off in range(0, n_total, ROW_BYTES):
        chunk = data[off : off + ROW_BYTES]
        n = len(chunk)
        padded = chunk + b'\x00' * (ROW_BYTES - n)
        fields = [f'n: {n}u']
        for i in range(ROW_WORDS):
            w = int.from_bytes(padded[i * 4 : (i + 1) * 4], 'little')
            fields.append(f'w{i}: 0x{w:x}')
        lines.append('  emit Out(' + ', '.join(fields) + ')\n')
    return ''.join(lines)


def encode_table(table_str: str) -> str:
    return encode_emits(table_str.encode('ascii'))


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return encode_emits(d.encode('ascii'))


def _slot(t):
    m = '@@LOFTLANG_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'.encode('ascii')\n"
        f"rw, rb = {ROW_WORDS}, {ROW_BYTES}\n"
        "lines = []\n"
        "for off in range(0, len(d), rb):\n"
        "    chunk = d[off:off+rb]\n"
        "    n = len(chunk)\n"
        "    pad = chunk + b'\\x00' * (rb - n)\n"
        "    fields = [f'n: {n}u'] + [f'w{i}: 0x{int.from_bytes(pad[i*4:i*4+4], \"little\"):x}' for i in range(rw)]\n"
        "    lines.append('  emit Out(' + ', '.join(fields) + ')\\n')\n"
        f"print({body!r}.replace({slot!r}, ''.join(lines)), end='')\n"
    )


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"const rw = {ROW_WORDS}, rb = {ROW_BYTES};\n"
        "const lines = [];\n"
        "for (let off = 0; off < d.length; off += rb) {\n"
        "  const n = Math.min(rb, d.length - off);\n"
        "  const fields = ['n: ' + n + 'u'];\n"
        "  for (let i = 0; i < rw; i++) {\n"
        "    let w = 0;\n"
        "    for (let j = 0; j < 4; j++) {\n"
        "      const k = i * 4 + j;\n"
        "      if (k < n) w |= (d.charCodeAt(off + k) << (j * 8)) >>> 0;\n"
        "    }\n"
        "    fields.push('w' + i + ': 0x' + (w >>> 0).toString(16));\n"
        "  }\n"
        "  lines.push('  emit Out(' + fields.join(', ') + ')\\n');\n"
        "}\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(lines.join('')));\n"
    )


def emit_loftlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = _header() + encode_emits(left.encode('ascii')) + D + encode_emits(right.encode('ascii')) + '}\n'
    return _make_source(raw, prog, 'loftlang')


wrap = {
    'loftlang': emit_loftlang,
}


_LOFT_CTRL_1 = """# Functions, build for loop, mutable var, and integer arithmetic
kind Out @World (b: u in 0..255) {}
fn sq(n: u) -> u { n * n }

build {
  var s: u = 0
  build for i in 1..6 { s = s + sq(i) }
  emit Out(b: 48u + s / 10u)
  emit Out(b: 48u + s % 10u)
  emit Out(b: 10u)
}
"""

_LOFT_CTRL_2 = """# Affine @World spaces, physical unit suffixes, range-refined kind, and emit
kind Orb @World (at: p3@World, r: m > 0m) {}
kind Out @World (b: u in 0..255) {}

build {
  let a = [3, 4, 0]@World
  let b = [0, 0, 0]@World
  let d = u32(length(a - b))
  emit Orb(at: a, r: 2.5m)
  emit Out(b: 48u + d)
  emit Out(b: 10u)
}
"""

_LOFT_CTRL_3 = """# Typed const [u; 2] array, if expression, and packed u32 word Out rows
kind Out @World (n: u in 1..4, w: u) {}
const WORDS: [u; 2] = [0x74666f6c, 0x00000a21]

build {
  let pick = if WORDS[0] > 0u { WORDS[0] } else { 0u }
  emit Out(n: 4u, w: pick)
  emit Out(n: 2u, w: WORDS[1])
}
"""

_LOFT_CTRL_4 = """# Explicit rigid transform place() across @Local -> @World spaces
kind Out @World (b: u in 0..255) {}

build {
  let xf = place([10, 0, 0]@World)
  let p = xf * [2, 3, 4]@Local
  let c = coords(p)
  let x = u32(c.x)
  emit Out(b: 48u + x / 10u)
  emit Out(b: 48u + x % 10u)
  emit Out(b: 10u)
}
"""


SPECS = {
    'loftlang': (
        'Loft Lang',
        'Unmodified Loft 3D meta-engine language (affine @Space types, physical units, range-refined kinds, typed const arrays, Stage-0 build/emit Out buffer capture) / Rust WASI',
        'https://github.com/nbardy/loft',
        [
            (_LOFT_CTRL_1, '55\n'),
            (_LOFT_CTRL_2, '5\n'),
            (_LOFT_CTRL_3, 'loft!\n'),
            (_LOFT_CTRL_4, '12\n'),
        ],
        [
            # E104: affine space mismatch between @World and @Local
            'kind Out @World (b: u in 0..255) {}\nbuild {\n  let d = [1, 0, 0]@World - [0, 0, 0]@Local\n  emit Out(b: u32(length(d)))\n}\n',
            # E602: byte range violation on Out.b
            'kind Out @World (b: u in 0..255) {}\nbuild {\n  emit Out(b: 300u)\n}\n',
            # E602: range violation on Orb after a valid Out emit (must exit non-zero with empty stdout)
            'kind Orb @World (r: m > 0m) {}\nkind Out @World (b: u in 0..255) {}\nbuild {\n  emit Out(b: 65u)\n  emit Orb(r: -1m)\n}\n',
            # E403: reading runtime `time` at build stage
            'kind Out @World (b: u in 0..255) {}\nbuild {\n  emit Out(b: u32(time))\n}\n',
            # E011: missing `kind Out` output buffer
            'kind Orb @World (r: m > 0m) {}\nbuild {\n  emit Orb(r: 1m)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {k: {'name': name, 'desc': desc, 'ref': ref} for k, (name, desc, ref, _, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'loftlang', [], tests, ref)
