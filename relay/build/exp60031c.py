import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _cp_atom(s):
    out = ["'"]
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("''")
        elif o == 10:
            out.append('\\n')
        elif o == 13:
            out.append('\\r')
        elif o == 9:
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}\\')
    out.append("'")
    return ''.join(out)


def _write_chunks(s):
    if not s:
        return []
    step = 65536
    return ['write(' + _cp_atom(s[i:i + step]) + ')' for i in range(0, len(s), step)]


def cp_emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _write_chunks(left) + ["write('" + D + "')"] + _write_chunks(right)
    code = ':- ' + ', '.join(parts) + '.\n'
    src = Source(code)
    src.raw = raw
    return src


def py_wrap(t):
    m = '__EXP60031_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + ".replace(" + json.dumps(m) + ",d),end='')\n"


def js_wrap(t):
    m = '__EXP60031_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + ".split(" + json.dumps(m) + ").join(d));\n"


wrap = {'cp60031': cp_emit}
labels = {'cp60031': ['CP', 'Concurrent Prolog guarded Horn clauses and read-only streams / CPython WASI']}

tests = [
    (
        """outstream([]) :- true | true.
outstream([X|Xs]) :- nonvar(X) | write(X), outstream(Xs?).

gen(0, []) :- true | true.
gen(N, [N|Xs]) :- N > 0 | N1 is N - 1, gen(N1, Xs).

:- outstream(S?), gen(3, S).
""",
        '321',
    ),
    (
        """fact(0, A, A) :- true | true.
fact(N, A, R) :- N > 0 | A1 is N * A, N1 is N - 1, fact(N1, A1, R).

:- fact(5, 1, F), write(F).
""",
        '120',
    ),
    (
        """merge([], Ys, Ys) :- true | true.
merge(Xs, [], Xs) :- true | true.
merge([X|Xs], Ys, [X|Zs]) :- true | merge(Ys, Xs, Zs).

out([]) :- true | nl.
out([H|T]) :- nonvar(H) | write(H), out(T?).

:- out(Z?), merge([a, b], [1, 2], Z).
""",
        'a1b2\n',
    ),
]

bad = {
    'cp60031': """outstream([]) :- true | true.
outstream([X|Xs]) :- nonvar(X) | write(X), outstream(Xs?).

:- outstream(S?).
"""
}


def register(reg):
    reg('cp60031', 'python', ['-B', '/tools/exp60031c.py', 'cp60031'], tests, 'pldb.io/concepts/cp.html')
