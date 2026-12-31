import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'int main() {{\n'
        f'  puts({_qstr(pre)});\n'
        f'  puts("{D}");\n'
        f'  puts({_qstr(post)});\n'
        f'  return 0;\n'
        f'}}\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'circle64030': emit}
labels = {
    'circle64030': [
        'circle-lang',
        'Sean Baxter Circle C++ (@meta compile-time imperative execution + runtime C++) / Python WASM',
    ]
}
tests = [
    (
        '@meta std::printf("CT:");\n'
        'int main() {\n'
        '  std::printf("RT");\n'
        '  return 0;\n'
        '}\n',
        'CT:RT',
    ),
    (
        'int main() {\n'
        '  @meta {\n'
        '    int acc = 0;\n'
        '    for (int i = 1; i <= 5; i++) acc += i;\n'
        '  }\n'
        '  std::printf("META=%d", acc);\n'
        '  return 0;\n'
        '}\n',
        'META=15',
    ),
    (
        'int fact(int n) {\n'
        '  if (n <= 1) return 1;\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        'int main() {\n'
        '  printf("%d", fact(5));\n'
        '  return 0;\n'
        '}\n',
        '120',
    ),
    (emit('circle:' + D).replace(D, 'ok'), 'circle:ok'),
]
bad = {
    'circle64030': [
        'void helper() { puts("no main"); }\n',
        'int main() { return missing_var; }\n',
        'int main() { @meta int x = 1 / 0; return x; }\n',
    ]
}


def register(reg):
    reg(
        'circle64030',
        'python',
        ['-B', '/tools/exp64030h.py', 'circle64030'],
        tests,
        'circle-lang.org',
    )
