import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s, escape_brace=False):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif escape_brace and ch == '{':
            out.append('\\{')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunks(s, step=65536):
    return [s[i:i + step] for i in range(0, len(s), step)]


def emit_lobster(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = [f'write "{_esc_dq(c)}"' for c in _chunks(a)]
    lines.append(f'write "{D}"')
    lines.extend(f'write "{_esc_dq(c)}"' for c in _chunks(b))
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    return res


def emit_hoon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = [f'"{_esc_dq(c, escape_brace=True)}"' for c in _chunks(a)]
    parts.append(f"(trip '{D}')")
    parts.extend(f'"{_esc_dq(c, escape_brace=True)}"' for c in _chunks(b))
    res = Source('(zing ~[' + ' '.join(parts) + '])\n')
    res.raw = raw
    return res


def emit_zeek(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = ['event zeek_init() {', '  local f = open("/dev/stdout");']
    for c in _chunks(a):
        lines.append(f'  write_file(f, "{_esc_dq(c)}");')
    lines.append(f'  write_file(f, "{D}");')
    for c in _chunks(b):
        lines.append(f'  write_file(f, "{_esc_dq(c)}");')
    lines.append('}')
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    return res


def emit_easylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = [f'write "{_esc_dq(c)}"' for c in _chunks(a)]
    lines.append(f'write "{D}"')
    lines.extend(f'write "{_esc_dq(c)}"' for c in _chunks(b))
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    return res


def emit_pico(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = [f'display("{_esc_dq(c)}")' for c in _chunks(a)]
    parts.append(f'display("{D}")')
    parts.extend(f'display("{_esc_dq(c)}")' for c in _chunks(b))
    res = Source('begin(\n  ' + ',\n  '.join(parts) + '\n)\n')
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"const d='{D}';std.out.puts("
        + json.dumps(t.replace(D, m))
        + f".split({json.dumps(m)}).join(d));"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"d='{D}';print("
        + json.dumps(t.replace(D, m))
        + f".replace({json.dumps(m)},d),end='')"
    )


SPECS = {
    'lobster65019': (
        'Lobster',
        'Indentation-based typed language with def, for(n)/_ iterators and vectors / QuickJS',
        'strlen.com/lobster/',
        [
            ('def add(a, b):\n    return a + b\nprint add(6, 7)', '13\n'),
            ('let sum = 0\nfor(5):\n    sum += _\nprint sum', '10\n'),
            ('let xs = [2, 4, 6]\nxs.push(8)\nfor(xs) v:\n    write v + " "', '2 4 6 8 '),
            ('let x = 9\nif x > 5:\n    print "hi"\nelse:\n    print "lo"', 'hi\n'),
        ],
        'def bad(:\nprint 1',
    ),
    'hoon65019': (
        'hoon',
        'Urbit subject-oriented rune functional language (|=, =~, ?:, |-, tapes) / QuickJS',
        'developers.urbit.org/reference/glossary/hoon',
        [
            ('((|=(n=@ud (mul n (add n 1)))) 6)', '42\n'),
            (
                '=+\n  x=10\n  =~\n    (add x 5)\n    (mul x 2)\n  ==',
                '20\n',
            ),
            (
                '=+\n  [n=5 acc=1]\n|-\n?:  =(n 0)\n  acc\n$(n (dec n), acc (mul acc n))',
                '120\n',
            ),
            (
                '=+\n  who="urbit"\n(cuss "hi {who}")',
                'HI URBIT',
            ),
        ],
        '((|=(n=@ud (add n))) 1)',
    ),
    'zeek65019': (
        'Zeek',
        'Event-driven network scripting language with zeek_init, functions, records and BIFs / QuickJS',
        'zeek.org/',
        [
            (
                'function sq(x: int): int { return x * x; }\n'
                'event zeek_init() { print sq(7); }',
                '49\n',
            ),
            (
                'type Pair: record { a: int; b: string; };\n'
                'event zeek_init() {\n'
                '  local p = record($a=4, $b="ok");\n'
                '  print fmt("%s:%d", to_upper(p$b), p$a);\n'
                '}',
                'OK:4\n',
            ),
            (
                'event zeek_init() {\n'
                '  local xs = vector(1, 2, 3, 4);\n'
                '  local s = 0;\n'
                '  for (x in xs) { s += x; }\n'
                '  print s, |xs|;\n'
                '}',
                '10, 4\n',
            ),
            (
                'event zeek_init() {\n'
                '  local f = open("/dev/stdout");\n'
                '  write_file(f, cat("Z", "eek"));\n'
                '}',
                'Zeek',
            ),
        ],
        'event zeek_init() { print unknownVar; }',
    ),
    'easylang65019': (
        'Easylang',
        'Dot-block imperative language with pass-by-reference proc &, 1-based arrays and $ strings / QuickJS',
        'easylang.online/',
        [
            (
                'func gcd a b .\n'
                '  while b <> 0\n'
                '    h = b\n'
                '    b = a mod b\n'
                '    a = h\n'
                '  .\n'
                '  return a\n'
                '.\n'
                'print gcd 182 28',
                '14\n',
            ),
            (
                'proc inc &x v .\n'
                '  x += v\n'
                '.\n'
                'n = 10\n'
                'inc n 32\n'
                'print n',
                '42\n',
            ),
            (
                'a$[] = [ "x" "y" "z" ]\n'
                'for s$ in a$[] : write s$ & "-"\n'
                'write len a$[]',
                'x-y-z-3',
            ),
            (
                's = 0\n'
                'for i = 1 to 5\n'
                '  if i mod 2 = 1 : s += i\n'
                '.\n'
                'print s',
                '9\n',
            ),
        ],
        'for i = 1 to 3\n  print i',
    ),
    'pico65019': (
        'Pico',
        'VUB Pico minimal functional/imperative language with : definitions, := mutation and 1-based tables / QuickJS',
        'en.wikipedia.org/wiki/Pico_(programming_language)',
        [
            ('fact(n): if(n = 0, 1, n * fact(n - 1));\ndisplay(fact(5))', '120'),
            ('s: 0; i: 1;\nwhile(i <= 4, begin(s := s + i, i := i + 1));\ndisplay(s)', '10'),
            ('t[4]: 0;\nt[2] := 7;\nt[3] := 9;\ndisplay(t[2] + t[3], ":", size(t))', '16:4'),
            ('display(implode(explode("abc")) + ":" + chr(65))', 'abc:A'),
        ],
        'missing := 10',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
wrap = {
    'lobster65019': emit_lobster,
    'hoon65019': emit_hoon,
    'zeek65019': emit_zeek,
    'easylang65019': emit_easylang,
    'pico65019': emit_pico,
}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp65019a_{k}.js'], tests, ref)
