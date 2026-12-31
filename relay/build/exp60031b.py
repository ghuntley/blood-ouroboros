import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _cay_str(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif o == 10:
            out.append('\\n')
        elif o == 13:
            out.append('\\r')
        elif o == 9:
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    out.append('"')
    return ''.join(out)


def _put_chunks(s):
    if not s:
        return []
    step = 65536
    return ['putStr ' + _cay_str(s[i:i + step]) for i in range(0, len(s), step)]


def cayenne_emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _put_chunks(left) + ['putStr "' + D + '"'] + _put_chunks(right)
    code = 'main :: IO Unit\nmain = ' + ' >> '.join(parts) + '\n'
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


wrap = {'cayenne60031': cayenne_emit}
labels = {'cayenne60031': ['Cayenne', 'Dependent types, Pi-types, ADTs and dependent structs / CPython WASI']}

tests = [
    (
        """choose :: (b :: Bool) -> if b then Int else String
choose b = case b of { True -> 42; False -> "no" }

main :: IO Unit
main = putStr (show (choose True)) >> putStr ":" >> putStr (choose False)
""",
        '42:no',
    ),
    (
        """data Nat = Zero | Succ Nat

plus :: Nat -> Nat -> Nat
plus a b = case a of { Zero -> b; Succ n -> Succ (plus n b) }

toInt :: Nat -> Int
toInt n = case n of { Zero -> 0; Succ k -> 1 + toInt k }

rec = struct { n :: Nat = Succ (Succ Zero); dbl :: Int = toInt (plus n n) }

main :: IO Unit
main = putStr (show rec.dbl)
""",
        '4',
    ),
    (
        """apply :: (a :: #) -> (b :: #) -> (a -> b) -> a -> b
apply a b f x = f x

main :: IO Unit
main = let msg = apply String String (\\(s :: String) -> s ++ ", world") "hello" in putStrLn msg
""",
        'hello, world\n',
    ),
]

bad = {
    'cayenne60031': """choose :: (b :: Bool) -> if b then Int else String
choose b = case b of { True -> "oops"; False -> "no" }

main :: IO Unit
main = putStr "bad"
"""
}


def register(reg):
    reg('cayenne60031', 'python', ['-B', '/tools/exp60031b.py', 'cayenne60031'], tests, 'en.wikipedia.org/wiki/Cayenne_(programming_language)')
