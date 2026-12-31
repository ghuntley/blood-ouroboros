import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('"')] = r'\"'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source(
        'node TextOut {\n'
        '  void evaluate(Context ctx) {\n'
        '    emitValue<output_OUT>(ctx, "' + body + '");\n'
        '  }\n'
        '}\n'
        'patch Main {\n'
        '  instance TextOut t;\n'
        '  step;\n'
        '  watch t.OUT, 0;\n'
        '}\n'
    )
    t.raw = raw
    return t

def py_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"

def js_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"

labels = {
    'xod63012': ['Xod', 'XOD dataflow node and patch programming language / CPython WASI']
}

wrap = {'xod63012': emit}

bad = {
    'xod63012': 'node A { void evaluate(Context ctx) {} }\npatch Main { instance A a; step; watch a.MISSING; }\n'
}

_tests = [
    (
        'node Counter {\n  Number counterValue = 0;\n  void evaluate(Context ctx) {\n    if (isInputDirty<input_INC>(ctx)) {\n      counterValue += 1;\n    }\n    emitValue<output_OUT>(ctx, counterValue);\n  }\n}\npatch Main {\n  instance Counter c;\n  pulse c.INC; step;\n  pulse c.INC; step;\n  pulse c.INC; step;\n  watch c.OUT;\n}\n',
        '3\n',
    ),
    (
        'node CosNode {\n  void evaluate(Context ctx) {\n    Number rad = ignition::getValue<input_RAD>(ctx);\n    emitValue<output_VAL>(ctx, round(cos(rad)));\n  }\n}\nnode Scale {\n  void evaluate(Context ctx) {\n    Number x = getValue<input_X>(ctx);\n    emitValue<output_Y>(ctx, x * 42);\n  }\n}\npatch Main {\n  instance CosNode c(RAD = 0);\n  instance Scale s;\n  link c.VAL -> s.X;\n  step;\n  watch s.Y;\n}\n',
        '42\n',
    ),
    (
        'node Add {\n  void evaluate(Context ctx) {\n    emitValue<output_S>(ctx, getValue<input_A>(ctx) + getValue<input_B>(ctx));\n  }\n}\npatch Main {\n  instance Add a1(A = 3, B = 4);\n  instance Add a2(B = 5);\n  link a1.S -> a2.A;\n  step;\n  watch a2.S, 0;\n}\n',
        '12',
    ),
    (
        'node Latch {\n  Number v = 10;\n  void evaluate(Context ctx) {\n    if (isInputDirty<input_SET>(ctx)) {\n      v = getValue<input_SET>(ctx);\n    }\n    emitValue<output_OUT>(ctx, v);\n  }\n}\npatch Main {\n  instance Latch l;\n  step;\n  watch l.OUT;\n}\n',
        '10\n',
    ),
]

def register(reg):
    reg('xod63012', 'python', ['-B', '/tools/exp63012f.py', 'xod63012'], _tests, 'en.wikipedia.org/wiki/XOD_(programming_language)')
