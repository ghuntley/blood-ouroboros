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
    t = Source('main = putStr "' + raw.translate(_ESC) + '"\n')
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
    'curry64028': ['Curry', 'Functional-logic language: ADTs, pattern matching, non-determinism (?), free logic vars (=:=), do/putStr / CPython WASI'],
}

wrap = {'curry64028': emit}

bad = [
    'main = putStrLn (1 + )',
    'helper x = x + 1\n',
    'main = putStrLn missingSymbol\n',
]

_TESTS = [
    (
        'data Tree a = Leaf a | Node (Tree a) (Tree a)\n'
        'flatten (Leaf x) = [x]\n'
        'flatten (Node l r) = flatten l ++ flatten r\n'
        'main = putStrLn (show (flatten (Node (Leaf 1) (Node (Leaf 2) (Leaf 3)))))',
        '[1,2,3]\n',
    ),
    (
        'coin = 0 ? 1\n'
        'pairSum = let x free in if (x =:= 4) then x * 10 else 0\n'
        'main = do\n'
        '  putStr "c="\n'
        '  putStrLn (show coin)\n'
        '  putStr "p="\n'
        '  print pairSum',
        'c=0\np=40\n',
    ),
    (
        'qsort [] = []\n'
        'qsort (x:xs) = qsort [y | y <- xs, y < x] ++ [x] ++ qsort [y | y <- xs, y >= x]\n'
        'main = putStrLn (show (qsort [5, 2, 8, 1, 4]))',
        '[1,2,4,5,8]\n',
    ),
    (
        'fact 0 = 1\n'
        'fact n = n * fact (n - 1)\n'
        'main = putStrLn (show (map fact [1..5]))',
        '[1,2,6,24,120]\n',
    ),
]


def register(reg):
    reg(
        'curry64028',
        'python',
        ['-B', '/tools/exp64028a.py', 'curry64028'],
        _TESTS,
        'en.wikipedia.org/wiki/Curry_(programming_language)',
    )
