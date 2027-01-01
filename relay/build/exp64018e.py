import json

D = '__INSERT_TABLE__'
K = 'nqc64018'
REF = 'en.wikipedia.org/wiki/Not_Quite_C'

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
    return [f'PrintRaw("{_esc(s[i:i + 65536])}");' for i in range(0, len(s), 65536)]

def emit_nqc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'PrintRaw(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('task main() {\n  ' + ' '.join(stmts) + '\n}\n')
    src.raw = raw
    return src

labels = {
    K: ['Not Quite C', 'Dave Baum C-like language for LEGO Mindstorms RCX (task main, sub, repeat, OnFwd, SetSensor) / CPython WASI'],
}

wrap = {K: emit_nqc}

tests = [
    (
        '#define THRESHOLD 40\n'
        'task main() {\n'
        '  SetSensor(SENSOR_1, SENSOR_LIGHT);\n'
        '  OnFwd(OUT_A + OUT_C);\n'
        '  int steps = 0;\n'
        '  repeat(3) { steps += 10; }\n'
        '  Off(OUT_A + OUT_C);\n'
        '  Print("A=", MotorState(OUT_A), " steps=", steps + THRESHOLD);\n'
        '}\n',
        'A=OFF steps=70\n',
    ),
    (
        'sub drive(int times, int delta) {\n'
        '  int i;\n'
        '  int acc = 0;\n'
        '  for (i = 0; i < times; i++) { acc += delta; }\n'
        '  Display("Drive=", acc);\n'
        '}\n'
        'task main() {\n'
        '  OnFwd(OUT_B);\n'
        '  drive(4, 15);\n'
        '}\n',
        'Drive=60\n',
    ),
    (
        'int fact(int n) {\n'
        '  if (n <= 1) return 1;\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        'task main() {\n'
        '  int x = fact(5);\n'
        '  while (x > 125) { x -= 1; }\n'
        '  Print("Fact=", NumToStr(x));\n'
        '}\n',
        'Fact=120\n',
    ),
]

bad = {
    K: [
        'task main() { Error("rcx fault"); }',
        'sub helper() { Print(1); }',
        'task main() { int x = 1 / 0; }',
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
