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
    t = Source('def main(): Unit \\ IO = Console.print("' + raw.translate(_ESC) + '")\n')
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
    'flix64028': ['Flix', 'Functional-imperative-logic language: effect-tracked def (\\ IO), match, enum, first-class Datalog #{ ... }, query / CPython WASI'],
}

wrap = {'flix64028': emit}

bad = [
    'def main(): Unit = Console.print("missing effect")\n',
    'def helper(x: Int32): Int32 = x + 1\n',
    'def main(): Unit \\ IO = let x = ',
]

_TESTS = [
    (
        'rel Edge(String, String)\n'
        'rel Path(String, String)\n'
        'def main(): Unit \\ IO =\n'
        '    let db = #{\n'
        '        Edge("a", "b").\n'
        '        Edge("b", "c").\n'
        '        Path(x, y) :- Edge(x, y).\n'
        '        Path(x, z) :- Path(x, y), Edge(y, z).\n'
        '    };\n'
        '    let res = query db select (x, y) from Path(x, y);\n'
        '    Console.println(res)\n',
        'List#{(a, b), (a, c), (b, c)}\n',
    ),
    (
        'enum Expr {\n'
        '    case Lit(Int32),\n'
        '    case Add(Expr, Expr)\n'
        '}\n'
        'def eval(e: Expr): Int32 = match e {\n'
        '    case Lit(n) => n\n'
        '    case Add(l, r) => eval(l) + eval(r)\n'
        '}\n'
        'def main(): Unit \\ Console =\n'
        '    Console.println(eval(Add(Lit(19), Lit(23))))\n',
        '42\n',
    ),
    (
        'def main(): Unit \\ IO =\n'
        '    let xs = List#{1, 2, 3, 4};\n'
        '    let ys = List.map(x -> x * 10, List.filter(x -> x > 1, xs));\n'
        '    Console.print(ys)\n',
        'List#{20, 30, 40}',
    ),
    (
        'def square(n: Int32): Int32 = n * n\n'
        'def main(): Unit \\ IO =\n'
        '    let v = 6 |> square;\n'
        '    Console.println("v=" + v)\n',
        'v=36\n',
    ),
]


def register(reg):
    reg(
        'flix64028',
        'python',
        ['-B', '/tools/exp64028e.py', 'flix64028'],
        _TESTS,
        'en.wikipedia.org/wiki/Flix_(programming_language)',
    )
