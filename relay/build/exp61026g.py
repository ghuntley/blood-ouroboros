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
        f'void main(void) {{\n'
        f'  puts({_qstr(pre)});\n'
        f'  puts("{D}");\n'
        f'  puts({_qstr(post)});\n'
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


wrap = {'dspc61026': emit}
labels = {
    'dspc61026': [
        'DSP/C',
        'ACE DSP-C fixed-point and circular-buffer C extension / Python',
    ]
}
tests = [
    ('void main(void) {\n  _Fract a = 0.50r;\n  _Fract b = 0.25r;\n  _Accum acc = 1.00k;\n  acc += a * b;\n  printf("%f", acc);\n}\n', '1.12'),
    ('void main(void) {\n  _Sat _Fract s = 0.75r;\n  s += 0.50r;\n  printf("%f", s);\n}\n', '1.00'),
    ('void main(void) {\n  int ring[3] = {10, 20, 30};\n  circ int* p = ring;\n  p += 4;\n  printf("%d", *p);\n}\n', '20'),
    (emit('dsp:' + D).replace(D, 'mac'), 'dsp:mac'),
]
bad = {
    'dspc61026': [
        'void helper(void) {}',
        'void main(void) { printf("%d", 1 / 0); }',
        'void main(void) { unknown_var = 1; }',
    ]
}


def register(reg):
    reg(
        'dspc61026',
        'python',
        ['-B', '/tools/exp61026g.py', 'dspc61026'],
        tests,
        'www.embedded.com/dsp-c-a-standard-for-digital-signal-processing-in-c/',
    )
