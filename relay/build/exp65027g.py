import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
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


def _chunks(s, tmpl):
    if not s:
        return ''
    step = 65536
    return ''.join(tmpl.format(_esc_dq(s[i:i + step])) for i in range(0, len(s), step))


def emit_tamgu(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        _chunks(left, 'print({});\n')
        + 'print("' + D + '");\n'
        + _chunks(right, 'print({});\n')
    )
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


wrap = {'tamgu65027': emit_tamgu}
labels = {'tamgu65027': ['tamgu', 'Naver multi-paradigm imperative, list-comprehension and predicate logic language / CPython WASI']}

tests = [
    (
        """vector v = [x * 2 <- [1..5], x > 2];
print(v.sum());
""",
        '24',
    ),
    (
        """predicate parent, ancestor;
parent("Ada", "Bob");
parent("Bob", "Cy");
ancestor(X, Y) :- parent(X, Y);
ancestor(X, Z) :- parent(X, Y), ancestor(Y, Z);
vector res = ancestor("Ada", ?X);
print(res.join(":"));
""",
        'Bob:Cy',
    ),
    (
        """function fib(int n) {
  if (n <= 1) { return n; }
  return fib(n - 1) + fib(n - 2);
}
println(fib(7));
""",
        '13\n',
    ),
]

bad = {
    'tamgu65027': """int x = unknown_var + 1;
"""
}


def register(reg):
    reg('tamgu65027', 'python', ['-B', '/tools/exp65027g.py', 'tamgu65027'], tests, 'github.com/naver/tamgu')
