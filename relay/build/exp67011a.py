"""Build module for exp670/a11: verified eligible language from part11.csv (Ciao)."""

from __future__ import annotations

D = '__INSERT_TABLE__'


class Source(str):
    raw: str


def _esc_dq(s: str) -> str:
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _chunk(s: str, n: int = 65536) -> list[str]:
    return [s[i:i + n] for i in range(0, len(s), n)] if s else []


def _split_raw(raw: str) -> tuple[str, str]:
    if not isinstance(raw, str) or not raw.isascii():
        raise ValueError('raw must be an ASCII str')
    if raw.count(D) != 1:
        raise ValueError(f'raw must contain {D} exactly once')
    return raw.split(D, 1)


def _make_source(code: str, raw: str) -> Source:
    if not code.isascii():
        raise ValueError('Generated source is not ASCII')
    if code.count(D) != 1:
        raise ValueError(f'Expected 1 {D} marker, got {code.count(D)}')
    src = Source(code)
    src.raw = raw
    return src


def emit_ciao(raw: str) -> Source:
    left, right = _split_raw(raw)
    calls = [f'write("{_esc_dq(c)}")' for c in _chunk(left)]
    calls.append(f'write("{D}")')
    calls.extend(f'write("{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('?- ' + ', '.join(calls) + '.\n', raw)


def dyn(d: str, k: str | None = None) -> str:
    return d


def _wrap_common(t: Source):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t: Source) -> str:
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t: Source) -> str:
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'ciao67011': {
        'label': ('Ciao', 'Multiparadigm Logic / Functional / Assertions'),
        'ref': 'https://pldb.io/concepts/ciao-programming-language.html',
        'emit': emit_ciao,
        'tests': [
            # Test 1: Ciao module + fsyntax (:= and ~)
            (
                ':- module(fact_mod, [main/0], [fsyntax]).\n'
                'fact(0) := 1 :- !.\n'
                'fact(N) := N * ~fact(N1) :- N > 0, N1 is N - 1.\n'
                'main :- F is ~fact(5), write("FACT5="), write(F), nl.\n',
                'FACT5=120\n',
            ),
            # Test 2: Ciao assertions (:- pred ...) validating argument types/modes
            (
                ':- module(assert_mod, [main/0], [assertions]).\n'
                ':- pred add_ints(int, int, var).\n'
                'add_ints(A, B, C) :- C is A + B.\n'
                'main :- add_ints(19, 23, S), write(S), nl.\n',
                '42\n',
            ),
            # Test 3: Ciao hiord (maplist + functional predicate)
            (
                ':- module(hiord_mod, [main/0], [fsyntax, hiord]).\n'
                'sq(X) := X * X.\n'
                'main :- maplist(sq, [1, 2, 3, 4], Ys), write(Ys), nl.\n',
                '[1,4,9,16]\n',
            ),
            # Test 4: Ciao quicksort with cut (!) from Wikipedia example
            (
                ':- module(qsort, [qsort/2], []).\n'
                'qsort(Data, Out) :- qsort_(Data, Out, []).\n'
                'qsort_([], R, R).\n'
                'qsort_([X|L], R, R0) :-\n'
                '    partition(L, X, L1, L2),\n'
                '    qsort_(L2, R1, R0),\n'
                '    qsort_(L1, R, [X|R1]).\n'
                'partition([], _, [], []).\n'
                'partition([X|L], Y, [X|L1], L2) :- X =< Y, !, partition(L, Y, L1, L2).\n'
                'partition([X|L], Y, L1, [X|L2]) :- partition(L, Y, L1, L2).\n'
                '?- qsort([5, 2, 3, 4, 1], X), write(X), nl.\n',
                '[1,2,3,4,5]\n',
            ),
        ],
        'bad': [
            # Assertion violation: passing atom instead of int
            ':- pred add_ints(int, int, var).\nadd_ints(A, B, C) :- C is A + B.\n?- add_ints(bad, 2, X).\n',
            # Failed query
            'p(1).\n?- p(2).\n',
            # Undefined predicate
            '?- no_such_pred(1).\n',
        ],
    },
}

labels = {k: v['label'] for k, v in SPECS.items()}
wrap = {k: v['emit'] for k, v in SPECS.items()}
bad = {k: v['bad'] for k, v in SPECS.items()}


def register(reg):
    for k, spec in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67011a.py', k], spec['tests'], spec['ref'])
