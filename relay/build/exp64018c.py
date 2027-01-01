import json

D = '__INSERT_TABLE__'
K = 'ark64018'
REF = 'pldb.io/concepts/ark-lang.html'

class Source(str):
    pass

def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif o == 0: out.append('\\0')
        elif ch in '<>': out.append(f'\\x{o:02x}')
        elif 32 <= o <= 126: out.append(ch)
        else: out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f'C::fwrite_raw(c"{_esc(s[i:i + 65536])}");' for i in range(0, len(s), 65536)]

def emit_ark(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    parts = _emit_chunks(pre) + [f'C::fwrite_raw(c<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('pub func main() -> int {\n' + '\n'.join(parts) + '\nreturn 0;\n}\n')
    src.raw = raw
    return src

labels = {
    K: ['Ark', 'Felix Angell 2014 pragmatic systems language ([c] func, pub func main, mut :=, for, C::printf) / QuickJS'],
}

wrap = {K: emit_ark}

tests = [
    (
        '[c] func printf(fmt: ^u8, ...);\n'
        'pub func main() -> int {\n'
        '  mut i := 1;\n'
        '  mut sum := 0;\n'
        '  for i <= 5 {\n'
        '    sum += i;\n'
        '    i += 1;\n'
        '  }\n'
        '  C::printf(c"Sum=%d\\n", sum);\n'
        '  return 0;\n'
        '}\n',
        'Sum=15\n',
    ),
    (
        '[c] func printf(fmt: ^u8, ...);\n'
        'func fib(n: int) -> int {\n'
        '  if n <= 1 { return n; }\n'
        '  return fib(n - 1) + fib(n - 2);\n'
        '}\n'
        'pub func main() -> int {\n'
        '  C::printf(c"Fib=%d\\n", fib(7));\n'
        '  return 0;\n'
        '}\n',
        'Fib=13\n',
    ),
    (
        '[c] func puts(s: ^u8);\n'
        'pub func main() -> int {\n'
        '  x: int = 42;\n'
        '  if x > 40 { C::puts(c"ok"); } else { C::puts(c"no"); }\n'
        '  return 0;\n'
        '}\n',
        'ok\n',
    ),
]

bad = {
    K: [
        'pub func main() -> int { panic(c"ark boom"); return 1; }',
        'pub func not_main() -> int { return 0; }',
        'pub func main() -> int { return 1 / 0; }',
    ]
}

def register(reg):
    reg(K, 'qjs', ['--std', '--script', f'/tools/exp64018a_{K}.js'], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.split({json.dumps(mark)}).join(d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
