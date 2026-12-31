D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _emit_corth_text(s):
    out = []
    buf = []

    def flush():
        if buf:
            out.append('"' + ''.join(buf) + '" dump_s')
            buf.clear()

    for c in s:
        o = ord(c)
        if c == '\n':
            buf.append('\\n')
        elif c == '\r':
            buf.append('\\r')
        elif c == '\t':
            buf.append('\\t')
        elif c == '"' or c == '\\' or o < 32 or o == 127:
            flush()
            out.append(f'{o} dump_c')
        else:
            buf.append(c)
    flush()
    return out


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_corth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    parts.extend(_emit_corth_text(left))
    parts.append('"' + D + '" dump_s')
    parts.extend(_emit_corth_text(right))
    prog = '\n'.join(parts) + '\n'
    return _make_source(raw, prog, 'corth88001')


wrap = {
    'corth88001': emit_corth,
}


_CORTH_CTRL_1 = """\
// Arithmetic, equality comparison, conditional branching, and dump_s
34 35 + #
10 dump_c
500 80 - 420 = if
  "eq\\n" dump_s
else
  "ne\\n" dump_s
endif
"""

_CORTH_CTRL_2 = """\
// While loop sum 1..5, stack ops, bitwise ops, and mod
0 1
while dup 5 <= do
  swap over + swap 1 +
endwhile
drop dump
10 dump_c
7 14 and # 32 dump_c
7 14 or # 32 dump_c
1 3 << # 32 dump_c
32 2 >> # 32 dump_c
20 15 mod # 10 dump_c
"""

_CORTH_CTRL_3 = """\
// Memory store/load and length_s
mem 67 storeb
mem 1 + 111 storeb
mem 2 + 114 storeb
mem 3 + 116 storeb
mem 4 + 104 storeb
mem 5 + 0 storeb
mem dup length_s #
58 dump_c 32 dump_c
mem dump_s
10 dump_c
mem 8 + 4660 storew
mem 8 + loadw #
10 dump_c
"""

_CORTH_CTRL_4 = """\
// String escapes, twodup, comparisons, and arithmetic
"alpha\\tbeta\\n" dup length_s # 32 dump_c dump_s
10 20 twodup < if
  * #
else
  + #
endif
10 dump_c
105 4 * 420 >= if
  9 3 && # 32 dump_c 9 3 || # 10 dump_c
endif
"""


SPECS = {
    'corth88001': (
        'Corth',
        'Corth stack-based language (+,-,*,/,%/mod,=,<,>,<=,>=,<</shl,>>/shr,&&/and,||/or,#/dump,dump_c,dump_s,dup,twodup,drop,swap,over,if/else/endif,while/do/endwhile,mem,store*/load*,length_s,//) / CPython WASI',
        'https://github.com/LensPlaysGames/Corth',
        [
            (_CORTH_CTRL_1, '69\neq\n'),
            (_CORTH_CTRL_2, '15\n6 15 8 8 5\n'),
            (_CORTH_CTRL_3, '5: Corth\n4660\n'),
            (_CORTH_CTRL_4, '11 alpha\tbeta\n200\n1 11\n'),
        ],
        [
            '',
            '+ #',
            '1 if 42 #',
            '"unterminated',
            'unknown_corth_word #',
            '10 0 / #',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88001a.py', k], tests, ref)
