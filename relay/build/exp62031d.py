import json

D = '__INSERT_TABLE__'
K = 'modl62031'
REF = 'pldb.io/concepts/modl.html'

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
        elif o == 0:
            out.append('\\0')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f'emitraw("{_esc(s[i:i + 65536])}");' for i in range(0, len(s), 65536)]

def emit_modl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'emitraw(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('on Simulate { ' + ' '.join(stmts) + ' }\n')
    src.raw = raw
    return src

labels = {
    K: ['modl', 'ExtendSim 1987 C-like discrete-event simulation language with on Initialize/Simulate handlers / QuickJS'],
}

wrap = {K: emit_modl}

tests = [
    (
        'integer total;\n'
        'on Initialize { total = 0; NumSteps = 4; }\n'
        'on Simulate { total = total + (CurrentStep + 1) * 2; }\n'
        'on Final { ShowMessage("Total=", total); }\n',
        'Total=20\n',
    ),
    (
        'real val;\n'
        'on Simulate {\n'
        '  integer flag;\n'
        '  val = 62.5;\n'
        '  if (val > 50.0) { flag = 1; } else { flag = 0; }\n'
        '  Con1Out = flag;\n'
        '  ShowMessage("Flag=", Con1Out);\n'
        '}\n',
        'Flag=1\n',
    ),
    (
        'on Simulate {\n'
        '  integer i;\n'
        '  integer sum;\n'
        '  sum = 0;\n'
        '  for (i = 1; i <= 5; i++) { sum = sum + i; }\n'
        '  ShowMessage(sum);\n'
        '}\n',
        '15\n',
    ),
]

bad = {
    K: [
        'on Simulate { userError("boom"); }',
        'on Simulate { abort; }',
        'on Simulate { undeclared = 1; }',
    ]
}

def register(reg):
    reg(K, 'qjs', ['--std', '--script', f'/tools/exp62031a_{K}.js'], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
