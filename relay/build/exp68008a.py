"""Wave 680 Lane 08 (`exp68008`): Headache (lang that compiles to brainfuck)."""

import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    obj = Source(text)
    obj.raw = raw
    obj.k = k
    return obj


def _ha_emit_str(parts, s):
    # Escape \, ", \n, \t inside @"..." ; emit other control chars via @(N as char);
    for run in re.findall(r"[^\x00-\x08\x0b-\x1f\x7f]+|.", s, re.S):
        o = ord(run[0])
        if o == 13 or (o < 32 and o not in (9, 10)) or o == 127:
            parts.append(f'@({o} as char);')
        else:
            esc = (
                run.replace('\\', '\\\\')
                .replace('"', '\\"')
                .replace('\n', '\\n')
                .replace('\t', '\\t')
            )
            parts.append(f'@"{esc}";')


def emit_headachebf(raw):
    left, right = raw.split(D, 1)
    parts = []
    if left:
        _ha_emit_str(parts, left)
    parts.append(f'@"{D}";')
    if right:
        _ha_emit_str(parts, right)
    code = f"void main() {{\n  {' '.join(parts)}\n}}\n"
    return _make_source(raw, code, 'headachebf68008')


def _slot(s):
    tok = '@TBL68008@'
    while tok in s:
        tok = '@' + tok + '@'
    return tok


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"const d = {json.dumps(D)};\nstd.out.puts({tpl}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"d = {json.dumps(D)}\nprint({tpl}.replace({json.dumps(slot)}, d), end='')\n"


SPECS = {
    'headachebf68008': (
        'Headache (lang that compiles to brainfuck)',
        'LucasMW/Headache typed C-like imperative language (bit/byte/char/short/int, as casts, new arrays, functions, while/for/if, @ output) compiling to BF / CPython WASI',
        'https://esolangs.org/wiki/Headache_(lang_that_compiles_to_brainfuck)',
        emit_headachebf,
        [
            (
                'short factorial(short x) {\n'
                '  short y, z;\n'
                '  y = x;\n'
                '  z = 1;\n'
                '  while (y) {\n'
                '    z = y * z;\n'
                '    y--;\n'
                '  }\n'
                '  return z;\n'
                '}\n'
                'void main() {\n'
                '  @"5!="; @factorial(5); @"\\n";\n'
                '}\n',
                '5!=120\n',
            ),
            (
                'byte add(byte a, byte b) {\n'
                '  return (a + b) as byte;\n'
                '}\n'
                'void main() {\n'
                '  byte a, b;\n'
                '  a = add(250 as byte, 10 as byte);\n'
                '  b = 0/0 + 10/10;\n'
                '  @a; @":"; @b;\n'
                '}\n',
                '4:1',
            ),
            (
                'void main() {\n'
                '  char[] buf;\n'
                '  int i;\n'
                '  buf = new char[3];\n'
                '  buf[0] = 65 as char;\n'
                '  buf[1] = 100 as char;\n'
                '  buf[2] = 97 as char;\n'
                '  for (i = 0; i < 3; i++) {\n'
                '    @buf[i];\n'
                '  }\n'
                '}\n',
                'Ada',
            ),
            (
                'void main() {\n'
                '  short s;\n'
                '  s = 6 * 7;\n'
                '  if (s == 42) {\n'
                '    @"ok\\t"; @((s + 23) as char);\n'
                '  } else {\n'
                '    @"no";\n'
                '  }\n'
                '}\n',
                'ok\tA',
            ),
        ],
        'void main() {\n  byte x;\n  x = y + 1;\n  @x;\n}\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp68008a.py', k], tests, ref)
