import json

D = '__INSERT_TABLE__'
K = 'heron64018'
REF = 'pldb.io/concepts/heron-lang.html'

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
    return [f'write("{_esc(s[i:i + 65536])}");' for i in range(0, len(s), 65536)]

def emit_heron(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'write(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('language heron:std:0.1;\nmodule heron:main:0.1 {\n  function main() {\n    ' + ' '.join(stmts) + '\n  }\n}\n')
    src.raw = raw
    return src

labels = {
    K: ['Heron', 'Christopher Diggins 2016 pure functional statically-typed JS-like language (language, module, function, dot-chaining) / QuickJS'],
}

wrap = {K: emit_heron}

tests = [
    (
        'language heron:std:0.1;\n'
        'module heron:demo:0.1 {\n'
        '  function sumExpr(xs) = xs.reduce(0, op+);\n'
        '  function main() {\n'
        '    var xs = [1, 2, 3, 4, 5];\n'
        '    print(sumExpr(xs));\n'
        '  }\n'
        '}\n',
        '15\n',
    ),
    (
        'module heron:demo:0.1 {\n'
        '  function main() {\n'
        '    var xs = [2, 3, 4];\n'
        '    var sq = xs.map((x) => x * x);\n'
        '    print(sq.reduce(0, op+));\n'
        '  }\n'
        '}\n',
        '29\n',
    ),
    (
        'function fact(n) {\n'
        '  if (n <= 1) return 1;\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        'function main() {\n'
        '  var arr = [10, 20, 30];\n'
        '  print(fact(4) + arr.length);\n'
        '}\n',
        '27\n',
    ),
]

bad = {
    K: [
        'function main() { fail("heron boom"); }',
        'function onlyHelper() { return 1; }',
        'function main() { print(1 / 0); }',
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
