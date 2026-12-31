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


def emit_dinkc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        'void main(void)\n'
        '{\n'
        f'  debug("{_esc_c(a)}{D}{_esc_c(b)}");\n'
        '}\n'
    )
    return _make_source(raw, code, 'dinkc69024')


labels = {
    'dinkc69024': ['Dink Smallwood', '1998 Seth Robinson DinkC scripting language (&vars, void main(void), goto/labels, say/debug) / QuickJS WASI'],
}

wrap = {
    'dinkc69024': emit_dinkc,
}

bad = {
    'dinkc69024': [
        'void helper(void) { say("no main", 1); }\n',
        'void main(void) { &undeclared = 5; }\n',
    ],
}

SPECS = {
    'dinkc69024': (
        [
            (
                'void main(void)\n'
                '{\n'
                '  int &i = 1;\n'
                '  int &sum = 0;\n'
                'loop:\n'
                '  &sum += &i;\n'
                '  &i += 1;\n'
                '  if (&i <= 5)\n'
                '  {\n'
                '    goto loop;\n'
                '  }\n'
                '  say("sum=&sum", 1);\n'
                '}\n',
                'sum=15\n',
            ),
            (
                'int &global_v = 7;\n'
                'void add_scale(void)\n'
                '{\n'
                '  &global_v += &arg1 * 3;\n'
                '}\n'
                'void main(void)\n'
                '{\n'
                '  add_scale(4);\n'
                '  say("g=&global_v", 1);\n'
                '}\n',
                'g=19\n',
            ),
            (
                'void main(void)\n'
                '{\n'
                '  int &d = math_abs(-9);\n'
                '  if (&d > 5)\n'
                '  {\n'
                '    debug("dink:ok");\n'
                '  }\n'
                '}\n',
                'dink:ok',
            ),
        ],
        'https://pldb.io/concepts/dinkc.html',
    ),
}


def register(reg):
    for k, (tests, ref) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp69024b_{k}.js'], tests, ref)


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
