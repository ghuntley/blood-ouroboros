import json

D = '__INSERT_TABLE__'
K = 'egel64014'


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


def emit_egel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    args = [f'"{_esc(ch)}"' for ch in _chunks(left)]
    args.append(f'"{D}"')
    args.extend(f'"{_esc(ch)}"' for ch in _chunks(right))
    body = 'using System\n\ndef main = print ' + ' '.join(args) + '\n'
    res = Source(body)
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
    K: ['Egel', 'Untyped eager combinator-rewriting functional language with namespaces and pattern clauses / QuickJS'],
}

wrap = {K: emit_egel}

bad = {
    K: [
        'using System\n',
        'def main = [ 0 -> "ok" ] 99\n',
        'def main = unknownComb 1\n',
    ]
}


def register(reg):
    tests = [
        (
            'namespace Fibonacci (\n'
            '  using System\n'
            '  def fib = [ 0 -> 1 | 1 -> 1 | N -> fib (N - 2) + fib (N - 1) ]\n'
            ')\n'
            'using Fibonacci\n'
            'def main = fib 6\n',
            '13\n',
        ),
        (
            'using System\n'
            'def sumlist = [ {} -> 0 | { H | T } -> H + sumlist T ]\n'
            'def swap = [ (A, B) -> (B, A) ]\n'
            'def main = print (sumlist {3, 4, 5}) ":" (swap (1, 2))\n',
            '12:(2, 1)',
        ),
        (
            'using System\n'
            'def fact = [ 0 -> 1 | N -> N * fact (N - 1) ]\n'
            'def main = let R = fact 5 in print "5!=" R "\\n"\n',
            '5!=120\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014b_egel.js'], tests, 'https://egel-lang.github.io/')
