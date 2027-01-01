import json

D = '__INSERT_TABLE__'
K = 'calilang64018'
REF = 'pldb.io/concepts/cali-lang.html'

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
    return [f'console.print("{_esc(s[i:i + 65536])}");' for i in range(0, len(s), 65536)]

def emit_calilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'console.print(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('include console;\nclass Main {\n  public main(args) {\n    ' + ' '.join(stmts) + '\n  }\n}\n')
    src.raw = raw
    return src

labels = {
    K: ['Cali-Lang', '2015 embeddable OOP scripting language (include, enum, class, new, while, if, console.println) / CPython WASI'],
}

wrap = {K: emit_calilang}

tests = [
    (
        'include console;\n'
        'enum Status { OK; FAIL; }\n'
        'class Counter {\n'
        '  var count = 0;\n'
        '  function init(startVal) { this.count = startVal; }\n'
        '  function inc(step) { this.count += step; }\n'
        '}\n'
        'class App {\n'
        '  public main(args) {\n'
        '    var c = new Counter(10);\n'
        '    while (c.count < 25) { c.inc(5); }\n'
        '    console.println("Count=" + c.count + " Status=" + Status.OK);\n'
        '  }\n'
        '}\n',
        'Count=25 Status=0\n',
    ),
    (
        'class Base {\n'
        '  var val = 7;\n'
        '  function getVal() { return this.val; }\n'
        '}\n'
        'class Child : Base {\n'
        '  function doubled() { return this.getVal() * 2; }\n'
        '  public main(args) { print("Val=" + this.doubled()); }\n'
        '}\n',
        'Val=14\n',
    ),
    (
        'function fib(n) {\n'
        '  if (n <= 1) return n;\n'
        '  return fib(n - 1) + fib(n - 2);\n'
        '}\n'
        'function main(args) {\n'
        '  var xs = [fib(4), fib(5), fib(6)];\n'
        '  print("Seq=" + xs[0] + "," + xs[1] + "," + xs[2]);\n'
        '}\n',
        'Seq=3,5,8\n',
    ),
]

bad = {
    K: [
        'function main(args) { throw("cali boom"); }',
        'class NoMain { var x = 1; }',
        'function main(args) { print(1 / 0); }',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp64018b.py', K], tests, REF)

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
