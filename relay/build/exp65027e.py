import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_scribble(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '@':
            out.append('@@')
        elif o == 10 or o == 9 or (32 <= o <= 126):
            out.append(ch)
        else:
            out.append(f'@(integer->char {o})')
    return ''.join(out)


def emit_scribble(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = '#lang scribble/text\n' + _esc_scribble(left) + D + _esc_scribble(right)
    src = Source(code)
    src.raw = raw
    return src


def py_wrap(t):
    m = '__EXP65027_D__'
    while m in t:
        m = '_' + m + '_'
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(t.replace(D, m)) + ".replace(" + json.dumps(m) + ",d),end='')\n"


def js_wrap(t):
    m = '__EXP65027_D__'
    while m in t:
        m = '_' + m + '_'
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(t.replace(D, m)) + ".split(" + json.dumps(m) + ").join(d));\n"


wrap = {'scribble65027': emit_scribble}
labels = {'scribble65027': ['scribble', 'Racket @-expression text/document DSL (@cmd[datum]{body}, @define, @for) / CPython WASI']}

tests = [
    (
        """#lang scribble/text
@define[(greet who)]{Hello, @bold{@who}!}@;
@greet{Scribble}""",
        'Hello, **Scribble**!',
    ),
    (
        """#lang scribble/text
@define[n 6]@;
@for[(x (list 1 2 3))]{@|x|:@(* x n);}""",
        '1:6;2:12;3:18;',
    ),
    (
        """#lang scribble/text
@if[(= 2 2)]{yes}{no}@@@(string-upcase "ok")\n""",
        'yes@OK\n',
    ),
]

bad = {
    'scribble65027': """#lang scribble/text
@undefined_macro{oops}
"""
}


def register(reg):
    reg('scribble65027', 'python', ['-B', '/tools/exp65027e.py', 'scribble65027'], tests, 'github.com/racket/scribble')
