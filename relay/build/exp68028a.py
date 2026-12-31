import json
import re

D = '__INSERT_TABLE__'
KEY = 'microwave68028'
NAME = 'Microwave'
REF = 'https://esolangs.org/wiki/Microwave'

_ESC_TRANS = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
})
_CTRL_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')


class Source(str):
    pass


def _esc_dq(s):
    s = s.translate(_ESC_TRANS)
    if _CTRL_RE.search(s):
        s = _CTRL_RE.sub(lambda m: f'\\x{ord(m.group(0)):02x}', s)
    return s


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_microwave(raw):
    assert raw.count(D) == 1
    assert raw.isascii()
    left, right = raw.split(D)
    parts = ['mode int main() {\n']
    for ch in _chunk(left):
        parts.append('beep("' + _esc_dq(ch) + '");\n')
    parts.append('beep("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('beep("' + _esc_dq(ch) + '");\n')
    parts.append('return 0;\n}\n')
    text = ''.join(parts)
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = KEY
    return res


def dyn(d, k=None):
    return _esc_dq(d)


def _slot(t):
    m = '@SLOT@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "let enc = '';\n"
        "for (let i = 0; i < d.length; i++) {\n"
        "  const c = d.charCodeAt(i);\n"
        "  if (c === 92) enc += '\\\\\\\\';\n"
        "  else if (c === 34) enc += '\\\\\"';\n"
        "  else if (c === 10) enc += '\\\\n';\n"
        "  else if (c === 13) enc += '\\\\r';\n"
        "  else if (c === 9) enc += '\\\\t';\n"
        "  else if (c < 32 || c >= 127) enc += '\\\\x' + c.toString(16).padStart(2, '0');\n"
        "  else enc += d[i];\n"
        "}\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "out = []\n"
        "for ch in d:\n"
        "    o = ord(ch)\n"
        "    if ch == '\\\\': out.append('\\\\\\\\')\n"
        "    elif ch == '\"': out.append('\\\\\"')\n"
        "    elif ch == '\\n': out.append('\\\\n')\n"
        "    elif ch == '\\r': out.append('\\\\r')\n"
        "    elif ch == '\\t': out.append('\\\\t')\n"
        "    elif o < 32 or o >= 127: out.append(f'\\\\x{o:02x}')\n"
        "    else: out.append(ch)\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, ''.join(out)), end='')\n"
    )


TESTS = [
    (
        'mode int main() {\n'
        '  int heat = 42;\n'
        '  timer (3) {\n'
        '    beep("tick ");\n'
        '  }\n'
        '  beep("before=%d ", heat);\n'
        '  defrost heat;\n'
        '  beep("after=%d\\n", heat);\n'
        '  return 0;\n'
        '}\n',
        'tick tick tick before=42 after=0\n',
    ),
    (
        'mode int fact(int n) {\n'
        '  if (n <= 1) { return 1; }\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        'mode int main() {\n'
        '  int s = 0;\n'
        '  for (int i = 1; i <= 4; i++) {\n'
        '    s += i;\n'
        '  }\n'
        '  beep "sum=", s, ",f5=", fact(5), "\\n";\n'
        '  return 0;\n'
        '}\n',
        'sum=10,f5=120\n',
    ),
    (
        'mode int main() {\n'
        '  int[] xs = {10, 20, 30, 40};\n'
        '  auto mul = lambda (a, b) { return a * b; };\n'
        '  int idx = 0;\n'
        '  int acc = 0;\n'
        '  while (idx < 4) {\n'
        '    if (idx == 1) { idx++; continue; }\n'
        '    if (idx == 3) { break; }\n'
        '    acc += xs[idx];\n'
        '    idx++;\n'
        '  }\n'
        '  beep("%s\\n", "res=" + mul(acc, 2));\n'
        '  return 0;\n'
        '}\n',
        'res=80\n',
    ),
    (
        emit_microwave('a"b\\c\r\nd\n\x00\x7f__INSERT_TABLE__end\n').replace(D, 'Z'),
        'a"b\\c\r\nd\n\x00\x7fZend\n',
    ),
]

bad = {
    KEY: [
        'mode void helper() { beep("no main"); }\n',
        'mode int main() { int x = 1 return 0; }\n',
        'mode int main() { beep("%d", 10 / 0); return 0; }\n',
        'mode int main() { defrost missing; return 0; }\n',
    ]
}

labels = {
    KEY: [
        NAME,
        'Typed imperative C-like esolang (mode functions, timer loops, defrost, lambdas, arrays and beep/printf output) / CPython WASI',
    ]
}

wrap = {KEY: emit_microwave}


def register(reg):
    reg(KEY, 'python', ['-B', '/tools/exp68028a.py', KEY], TESTS, REF)
