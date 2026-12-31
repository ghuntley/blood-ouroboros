import json

D = '__INSERT_TABLE__'
K = 'lisaac64014'


class Source(str):
    pass


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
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


def _chunks(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_lisaac(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['Section Header\n  + name := MAIN;\nSection Public\n  - main <-\n  (\n']
    for ch in _chunks(left):
        parts.append(f'    "{_esc(ch)}".print;\n')
    parts.append(f'    "{D}".print;\n')
    for ch in _chunks(right):
        parts.append(f'    "{_esc(ch)}".print;\n')
    parts.append('  );\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"const d = '__INSERT_TABLE__';\nstd.out.puts({json.dumps(body)}.split({json.dumps(m)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({m!r}, d), end='')\n"


labels = {
    K: ['Lisaac', 'Prototype-based OOP language with Section Header/Public, slots, and blocks / QuickJS'],
}

wrap = {K: emit_lisaac}

bad = {
    K: [
        'Section Public\n  - main <- ( "no header".print; );\n',
        'Section Header\n  + name := MAIN;\nSection Public\n  - helper <- ( 1 );\n',
        'Section Header\n  + name := MAIN;\nSection Public\n  - main <- ( "unterminated );\n',
    ]
}


def register(reg):
    tests = [
        (
            'Section Header\n'
            '  + name := MAIN;\n'
            'Section Public\n'
            '  - factorial x:INTEGER : INTEGER <- (\n'
            '    + result:INTEGER;\n'
            '    (x <= 1).if {\n'
            '      result := 1;\n'
            '    } else {\n'
            '      result := x * factorial(x - 1);\n'
            '    };\n'
            '    result\n'
            '  );\n'
            '  - main <- (\n'
            '    factorial(6).print;\n'
            '    "\\n".print;\n'
            '  );\n',
            '720\n',
        ),
        (
            'Section Header\n'
            '  + name := MAIN;\n'
            'Section Public\n'
            '  - main <- (\n'
            '    1.to 4 do { i:INTEGER;\n'
            '      1.to i do { j:INTEGER;\n'
            '        \'*\'.print;\n'
            '      };\n'
            '      \'\\n\'.print;\n'
            '    };\n'
            '  );\n',
            '*\n**\n***\n****\n',
        ),
        (
            'Section Header\n'
            '  + name := MAIN;\n'
            'Section Public\n'
            '  - main <- (\n'
            '    + s:INTEGER := 0;\n'
            '    + k:INTEGER := 1;\n'
            '    { k <= 5 }.while_do {\n'
            '      s := s + k;\n'
            '      k := k + 1;\n'
            '    };\n'
            '    s.println;\n'
            '  );\n',
            '15\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014c_lisaac.js'], tests, 'https://pldb.io/concepts/lisaac.html')
