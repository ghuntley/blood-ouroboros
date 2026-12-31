D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    '\0': '\\0',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = dict(_JS_TRANS)


def emit(raw):
    t = Source('let out : Str = "' + raw.translate(_ESC) + '";\nout;\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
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
    mark = '__Z30M__'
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
    'cuneiform64028': ['cuneiform', 'Cuneiform functional scientific workflow language: def foreign tasks (*{...}*), pure def, records (<k=v>), projection (|), for/fold / CPython WASI'],
}

wrap = {'cuneiform64028': emit}

bad = [
    'let x : Int = "hello"; x;',
    '( missing_var | out );',
    'def f( x : Str ) -> Str { x',
]

_TESTS = [
    (
        'def greet( person : Str ) -> <out : Str>\n'
        'in Bash *{\n'
        '  out="Hello $person"\n'
        '}*\n'
        '( greet( person = "cuneiform" ) | out );\n',
        'Hello cuneiform',
    ),
    (
        'def wrap( s : Str ) -> <res : Str>\n'
        'in Python *{\n'
        '  res = "[" + s.upper() + "]"\n'
        '}*\n'
        'let xs : [Str] = ["a", "b", "c" : Str];\n'
        'let ys : [Str] = for x : Str <- xs do ( wrap( s = x ) | res ) : Str;\n'
        'fold acc : Str = "", y : Str <- ys do (acc + y);\n',
        '[A][B][C]',
    ),
    (
        'def fact( n : Int ) -> Int {\n'
        '  if n <= 1 then 1 else n * fact( n = n - 1 )\n'
        '}\n'
        'fact( n = 5 );\n',
        '120',
    ),
    (
        'let r : <a : Str, b : Int> = <a = "ok", b = 9>;\n'
        'if (r | b) == 9 then (r | a) else "no";\n',
        'ok',
    ),
]


def register(reg):
    reg(
        'cuneiform64028',
        'python',
        ['-B', '/tools/exp64028i.py', 'cuneiform64028'],
        _TESTS,
        'github.com/joergen7/cuneiform/',
    )
