import json

D = '__INSERT_TABLE__'
K = 'idris64014'


class Source(str):
    pass


def _esc(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunks(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_idris(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['module Main\n\nmain : IO ()\nmain = do\n']
    for ch in _chunks(left):
        lines.append(f'  putStr "{_esc(ch)}"\n')
    lines.append(f'  putStr "{D}"\n')
    for ch in _chunks(right):
        lines.append(f'  putStr "{_esc(ch)}"\n')
    res = Source(''.join(lines))
    res.raw = raw
    res.k = K
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"const d = '__INSERT_TABLE__';\nstd.out.puts({json.dumps(body)}.split({json.dumps(m)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({m!r}, d), end='')\n"


labels = {
    K: ['Idris', 'Dependently typed functional language with ADTs, pattern matching, where, and do IO / QuickJS'],
}

wrap = {K: emit_idris}

bad = {
    K: [
        'module Main\n',
        'module Main\nmain : IO ()\nmain = putStr "unterminated\n',
        'module Main\nmain : IO ()\nmain = putStrLn (show unknownVar)\n',
    ]
}


def register(reg):
    tests = [
        (
            'module Main\n\n'
            'data Nat = Z | S Nat\n\n'
            'toInt : Nat -> Int\n'
            'toInt Z = 0\n'
            'toInt (S k) = 1 + toInt k\n\n'
            'addNat : Nat -> Nat -> Nat\n'
            'addNat Z y = y\n'
            'addNat (S x) y = S (addNat x y)\n\n'
            'main : IO ()\n'
            'main = printLn (toInt (addNat (S (S Z)) (S (S (S Z)))))\n',
            '5\n',
        ),
        (
            'module Main\n\n'
            'fib : Int -> Int\n'
            'fib n = go n 0 1\n'
            '  where go : Int -> Int -> Int -> Int\n'
            '        go 0 a _ = a\n'
            '        go k a b = go (k - 1) b (a + b)\n\n'
            'main : IO ()\n'
            'main = do\n'
            '  let xs = map (\\x => x * x) [1, 2, 3, 4]\n'
            '  putStrLn (show (fib 10) ++ ":" ++ show (foldl (+) 0 xs))\n',
            '55:30\n',
        ),
        (
            'module Main\n\n'
            'classify : Int -> String\n'
            'classify n = case n of\n'
            '  0 => "zero"\n'
            '  1 => "one"\n'
            '  _ => if n < 0 then "neg" else "many"\n\n'
            'main : IO ()\n'
            'main = putStr (classify (-3) ++ "," ++ classify 0 ++ "," ++ classify 7)\n',
            'neg,zero,many',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014a_idris.js'], tests, 'https://www.idris-lang.org/')
