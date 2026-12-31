D = '__INSERT_TABLE__'


class Source(str):
    pass


def _dp_str_expr(s):
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            cur.append("''")
        elif o < 32 or o == 127:
            if cur:
                parts.append("'" + ''.join(cur) + "'")
                cur = []
            parts.append('chr(' + str(o) + ')')
        else:
            cur.append(ch)
    if cur:
        parts.append("'" + ''.join(cur) + "'")
    return ' + '.join(parts) if parts else "''"


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            'process main;\n'
            'begin\n'
            '  write(' + _dp_str_expr(a) + ');\n'
            "  write('" + D + "');\n"
            '  write(' + _dp_str_expr(b) + ');\n'
            'end.\n'
        )
    else:
        body = (
            'process main;\n'
            'begin\n'
            '  write(' + _dp_str_expr(raw) + ');\n'
            'end.\n'
        )
    s = Source(body)
    s.raw = raw
    return s


_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": '\\x27',
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z14M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "const d='"
        + D
        + "';std.out.puts('"
        + a.translate(_JS_TRANS)
        + mark
        + b.translate(_JS_TRANS)
        + "'.split('"
        + mark
        + "').join(d));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z14M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "d='"
        + D
        + "';print('"
        + a.translate(_PY_TRANS)
        + mark
        + b.translate(_PY_TRANS)
        + "'.replace('"
        + mark
        + "',d),end='')\n"
    )


labels = {
    'dp60014': ['Distributed Processes', 'Per Brinch Hansen concurrent process & guarded-region language / QuickJS'],
}

wrap = {'dp60014': emit}

bad = [
    'process a; var x: integer; begin when x > 0: write(x) end end.\n',   # deadlock
    'process a; begin x := 1 end.\n',                                    # undeclared variable
    'process a; begin if 1 = 2: write(1) end end.\n',                    # all guards false
]

_tests = [
    (
        'process consumer;\n'
        '  var got: integer;\n'
        'begin\n'
        '  buf.take(got);\n'
        '  write(got);\n'
        'end;\n'
        'process buf;\n'
        '  var val: integer; full: boolean;\n'
        '  proc put(x: integer);\n'
        '  begin\n'
        '    when not full: val := x; full := true end;\n'
        '  end;\n'
        '  proc take(var r: integer);\n'
        '  begin\n'
        '    when full: r := val; full := false end;\n'
        '  end;\n'
        'begin\n'
        '  full := false;\n'
        'end;\n'
        'process producer;\n'
        'begin\n'
        '  buf.put(42);\n'
        'end.\n',
        '42',
    ),
    (
        'process main;\n'
        '  var x, s: integer;\n'
        'begin\n'
        '  x := 4; s := 0;\n'
        '  do x > 0: s := s + x; x := x - 1 end;\n'
        '  if s = 10: writeln(s) | s <> 10: writeln(0) end;\n'
        'end.\n',
        '10\n',
    ),
    (
        'process acc;\n'
        '  var n: integer;\n'
        '  proc add(v: integer; var out: integer);\n'
        '  begin\n'
        '    n := n + v; out := n;\n'
        '  end;\n'
        'begin\n'
        '  n := 10;\n'
        'end;\n'
        'process driver;\n'
        '  var r: integer;\n'
        'begin\n'
        '  acc.add(5, r);\n'
        '  acc.add(7, r);\n'
        '  write(r);\n'
        'end.\n',
        '22',
    ),
]


def register(reg):
    reg(
        'dp60014',
        'qjs',
        ['--std', '--script', '/tools/exp60014d_dp60014.js'],
        _tests,
        'pldb.io/concepts/distributed-processes.html',
    )
