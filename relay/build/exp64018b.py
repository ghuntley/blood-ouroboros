import json

D = '__INSERT_TABLE__'
K = 'roda64018'
REF = 'github.com/fergusq/roda'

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
        elif 32 <= o <= 126: out.append(ch)
        else: out.append(ch)
    return ''.join(out)

def _emit_chunks(s):
    return [f'print("{_esc(s[i:i + 65536])}")' for i in range(0, len(s), 65536)]

def emit_roda(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    parts = _emit_chunks(pre) + [f'print(<<<{D}>>>)'] + _emit_chunks(post)
    src = Source('main {\n' + '\n'.join(parts) + '\n}\n')
    src.raw = raw
    return src

labels = {
    K: ['Röda', 'Iikka Hauhio 2016 stream-oriented scripting language (main, pipes |, seq, :=, +=, print) / QuickJS'],
}

wrap = {K: emit_roda}

tests = [
    (
        'main {\n'
        '  sum := 0\n'
        '  seq 1, 5 | { |x|\n'
        '    if x % 2 == 1 {\n'
        '      sum += x * x\n'
        '    }\n'
        '  }\n'
        '  println sum\n'
        '}\n',
        '35\n',
    ),
    (
        'function fact(n) {\n'
        '  if n <= 1 { return 1 }\n'
        '  return n * fact(n - 1)\n'
        '}\n'
        'main {\n'
        '  print("Fact=")\n'
        '  println(fact(5))\n'
        '}\n',
        'Fact=120\n',
    ),
    (
        'main {\n'
        '  xs := [2, 3]\n'
        '  xs += 5\n'
        '  total := 0\n'
        '  for p in xs {\n'
        '    total += p\n'
        '  }\n'
        '  println total\n'
        '}\n',
        '10\n',
    ),
]

bad = {
    K: [
        'main { error("roda boom") }',
        'main { println(1 / 0) }',
        'main { if 1 == 1 }',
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
