import json

D = '__INSERT_TABLE__'
K = 'cone64014'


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


def emit_cone(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['mod main;\nimport stdio use *;\n\nfn main() {\n']
    for ch in _chunks(left):
        lines.append(f'  print <- "{_esc(ch)}";\n')
    lines.append(f'  print <- "{D}";\n')
    for ch in _chunks(right):
        lines.append(f'  print <- "{_esc(ch)}";\n')
    lines.append('}\n')
    res = Source(''.join(lines))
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
    K: ['Cone', 'Cone systems language with <- send operator, block expressions, structs, and let/var permissions / QuickJS'],
}

wrap = {K: emit_cone}

bad = {
    K: [
        'mod empty;\n',
        'mod main;\nfn main() {\n  let x = 1;\n  x = 2;\n}\n',
        'mod main;\nfn main() {\n  print <- missingVar;\n}\n',
    ]
}


def register(reg):
    tests = [
        (
            'mod moonday;\n'
            'import stdio use *;\n\n'
            'fn main() {\n'
            '  let day = 20;\n'
            '  let month = 7;\n'
            '  let year = 1969;\n'
            '  let weekday = {\n'
            '    let century = year / 100;\n'
            '    let inCentury = year % 100;\n'
            '    (day + 13 * (month + 1) / 5 + inCentury + inCentury / 4 + century / 4 + 5 * century) % 7\n'
            '  };\n'
            '  print <- "Weekday=", weekday, "\\n";\n'
            '}\n',
            'Weekday=1\n',
        ),
        (
            'mod series;\n'
            'import stdio use *;\n\n'
            'fn fact(n: i32 = 5) i32 {\n'
            '  var acc = 1;\n'
            '  var k = n;\n'
            '  while k > 1 {\n'
            '    acc *= k;\n'
            '    k -= 1;\n'
            '  }\n'
            '  acc\n'
            '}\n\n'
            'fn main() {\n'
            '  print <- fact(), ",", fact(6);\n'
            '}\n',
            '120,720',
        ),
        (
            'mod pt;\n'
            'import stdio use *;\n\n'
            'struct Point { x: i32; y: i32; }\n\n'
            'fn main() {\n'
            '  let p = Point(3, 4);\n'
            '  var sum = 0;\n'
            '  each i in 1..5 {\n'
            '    sum += i;\n'
            '  }\n'
            '  print <- p.x * p.x + p.y * p.y, ":", sum, "\\n";\n'
            '}\n',
            '25:10\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014f_cone.js'], tests, 'https://cone.jondgoodwin.com/')
