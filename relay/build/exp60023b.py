import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _lit(s):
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
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return '"' + ''.join(out) + '"'


def _chunks(s, step=65536):
    return [f'write({_lit(s[i:i + step])});' for i in range(0, len(s), step)]


def emit_kaleidoscope(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _chunks(left) + [f'write("{D}");'] + _chunks(right)
    code = '\n'.join(parts) + '\n'
    res = Source(code)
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


labels = {
    'kaleid60023': [
        'Kaleidoscope',
        'Constraint imperative classes, always/once multi-way invariants and control flow / QuickJS',
    ]
}

wrap = {'kaleid60023': emit_kaleidoscope}

bad = {'kaleid60023': 'always: x = ;'}

TESTS = [
    (
        'var c := 0;\nvar f := 0;\nalways: f = c * 2 + 30;\n'
        'c := 10;\ndisplay_number(f);\nc := 25;\ndisplay_number(f);',
        '50\n80\n',
    ),
    (
        'class Rect\n  var w := 3;\n  var h := 4;\n  var area := 0;\n'
        '  always: area = w * h;\nend Rect;\n'
        'var r := new Rect();\nr.w := 7;\nwrite(r.area);',
        '28',
    ),
    (
        'var i := 1;\nvar s := 0;\nwhile i <= 5 do\n'
        '  if i % 2 == 1 then s := s + i; end if;\n'
        '  i := i + 1;\nend while;\nwrite(s);',
        '9',
    ),
    (
        'var x := 0;\nvar y := 6;\nonce: x + 4 = y * 2;\nwrite("x=" + x);',
        'x=8',
    ),
]


def register(reg):
    reg(
        'kaleid60023',
        'qjs',
        ['--std', '--script', '/tools/exp60023b_kaleid60023.js'],
        TESTS,
        'en.wikipedia.org/wiki/Kaleidoscope_(programming_language)',
    )
