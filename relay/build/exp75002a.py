"""Wave 750 Lane 02 (`exp75002`): sub (Andrej Bauer PL Zoo)."""

import json

MARKER = '__INSERT_TABLE__'


class Source(str):
    def __new__(cls, src, raw, k):
        obj = super().__new__(cls, src)
        obj.raw = raw
        obj.k = k
        return obj


def _src(s, raw, k):
    assert isinstance(s, str) and s.isascii()
    assert s.count(MARKER) == 1
    return Source(s, raw, k)


def _split_raw(raw):
    assert raw.count(MARKER) == 1, f'Expected 1 {MARKER}, found {raw.count(MARKER)}'
    return raw.split(MARKER, 1)


def _chunk(raw, n=16000):
    return [raw[i:i + n] for i in range(0, len(raw), n)] or ['']


def _esc_dq(s):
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
    return ''.join(out)


def emit_sub(raw):
    pre, post = _split_raw(raw)
    stmts = [f'print_string "{_esc_dq(c)}"' for c in _chunk(pre)]
    stmts.append(f'print_string "{MARKER}"')
    stmts.extend(f'print_string "{_esc_dq(c)}"' for c in _chunk(post))
    return _src(';\n'.join(stmts) + '\n', raw, 'sub75002')


wrap = {
    'sub75002': emit_sub,
}

labels = {
    'sub75002': ['sub', 'Andrej Bauer PL Zoo statically-typed functional+mutable-record language with structural subtyping / CPython WASI'],
}

bad = {
    'sub75002': [
        'let f = fun (r : { x : int, y : int }) -> r.x + r.y in f { x = 10 }\n',
        'let p = { a = 1 } in p.a := true\n',
    ],
}


def _tests_sub():
    t1 = (
        'let get_x = fun (p : { x : int }) -> p.x in\n'
        'let p2 = { x = 10, y = 20 } in\n'
        'let p3 = { x = 5, y = 7, label = "pt" } in\n'
        'print_int (get_x p2 + get_x p3);\n'
        'print_newline ()\n'
    )
    e1 = '15\n'

    t2 = (
        'let c = { count = 1, tag = "step" } in\n'
        'let bump = fun (r : { count : int }) -> r.count := r.count + 4 in\n'
        'bump c;\n'
        'bump c;\n'
        'print_string (c.tag ^ "="); print_int c.count; print_newline ()\n'
    )
    e2 = 'step=9\n'

    t3 = (
        'let rec fact (n : int) : int =\n'
        '  if n <= 1 then 1 else n * (fact (n - 1))\n'
        'in\n'
        'print_int (fact 6);\n'
        'print_newline ()\n'
    )
    e3 = '720\n'

    raw4 = f'sub\t"ok"\n{MARKER}end'
    t4 = emit_sub(raw4).replace(MARKER, '<TBL>')
    e4 = 'sub\t"ok"\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def register(reg):
    reg('sub75002', 'python', ['-B', '/tools/exp75002a.py', 'sub75002'], _tests_sub(), 'http://plzoo.andrej.com/language/sub.html')


def js_wrap(t):
    pre, post = _split_raw(t)
    out = (
        f'const a = {json.dumps(pre, ensure_ascii=True)};\n'
        f'const m = "{MARKER}";\n'
        f'const b = {json.dumps(post, ensure_ascii=True)};\n'
        'std.out.puts(a + m + b);\n'
    )
    return _src(out, t, 'js')


def py_wrap(t):
    pre, post = _split_raw(t)
    out = (
        'import sys\n'
        f'a = {json.dumps(pre, ensure_ascii=True)}\n'
        f'm = "{MARKER}"\n'
        f'b = {json.dumps(post, ensure_ascii=True)}\n'
        'sys.stdout.write(a + m + b)\n'
    )
    return _src(out, t, 'py')
