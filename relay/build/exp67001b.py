import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    t = Source(text)
    t.raw = raw
    t.k = k
    return t


def _esc_c(s):
    if not s:
        return ''
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_comm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f'print "{_esc_c(a)}{D}{_esc_c(b)}"\n', 'comm67001')


labels = {
    'comm67001': ['comm', 'Andrej Bauer PL Zoo imperative procedural language (let-in shadowing, while/do/done, if/then/else, skip, print) / QuickJS WASI'],
}

wrap = {
    'comm67001': emit_comm,
}

bad = {
    'comm67001': [
        'x := 5; print x\n',
        'while true do\n',
    ],
}

SPECS = {
    'comm67001': (
        [
            (
                'let x := 10 in (\n'
                '  let x := 4 in (x := x * 3; print x);\n'
                '  print x\n'
                ')\n',
                '12\n10\n',
            ),
            (
                'let n := 5 in\n'
                'let acc := 0 in (\n'
                '  while n > 0 do (\n'
                '    if n % 2 = 1 then acc := acc + n else skip end;\n'
                '    n := n - 1\n'
                '  ) done;\n'
                '  print acc\n'
                ')\n',
                '9\n',
            ),
            (
                'print "comm:ok"\n',
                'comm:ok',
            ),
        ],
        'http://plzoo.andrej.com/language/comm.html',
    ),
}


def register(reg):
    for k, (tests, ref) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp67001b_{k}.js'], tests, ref)


def js_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'const a = ' + json.dumps(a_marker) + ';\n'
        'const d = "' + D + '";\n'
        'const b = ' + json.dumps(b_marker) + ';\n'
        'std.out.puts(a + d + b);\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'import sys\n'
        'a = ' + repr(a_marker) + '\n'
        'd = "' + D + '"\n'
        'b = ' + repr(b_marker) + '\n'
        '_ = sys.stdout.write(a + d + b)\n'
    )
