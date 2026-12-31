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
        f'  PUTS({_qstr(pre)});\n'
        f'  PUTS("{D}");\n'
        f'  PUTS({_qstr(post)});\n'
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


wrap = {'cmm61026': emit}
labels = {
    'cmm61026': [
        'Cmm',
        'Sphinx C-- C and inline x86 assembly hybrid / QuickJS',
    ]
}
tests = [
    ('#pragma option ia\nint counter = 40;\nvoid main(void) {\n  asm { mov eax, counter; inc eax; inc eax; mov counter, eax; }\n  PRINTN(counter);\n}\n', '42'),
    ('void main(void) {\n  byte b = 250;\n  word w = 300;\n  b = b + 10;\n  PRINTN(b + w);\n}\n', '304'),
    ('void main(void) {\n  int i = 0;\n  while (i < 3) {\n    $ mov eax, 65;\n    $ add eax, i;\n    $ putc eax;\n    i++;\n  }\n}\n', 'ABC'),
    (emit('cmm:' + D).replace(D, 'x86'), 'cmm:x86'),
]
bad = {
    'cmm61026': [
        'void helper(void) {}',
        'void main(void) { asm { badop eax; } }',
        'void main(void) { int x = 1 / 0; }',
    ]
}


def register(reg):
    reg(
        'cmm61026',
        'qjs',
        ['--std', '--script', '/tools/exp61026e_cmm.js'],
        tests,
        'en.wikipedia.org/wiki/Sphinx_C--',
    )
