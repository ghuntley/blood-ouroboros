# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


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
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        '  r1 = msg\n'
        '  r2 = msg_end - msg - 1\n'
        '  if (r2 < 0) goto done\n'
        'loop:\n'
        '  *0xff0000 = *r1++\n'
        '  if (r2-- > 0) goto loop\n'
        'done:\n'
        '  bkpt\n'
        '* = 0x010000\n'
        'msg:\n'
        '  .text "' + _esc(a) + D + _esc(b) + '"\n'
        'msg_end:\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'dsp3266008': ['DSP32 Assembly Language', 'AT&T WE DSP32 / DSP32C algebraic DSP assembly VM / QuickJS'],
}

wrap = {
    'dsp3266008': emit,
}

tests = [
    (
        '; DAU multiply-accumulate FIR dot product\n'
        '  r2 = vec_x\n'
        '  r3 = vec_h\n'
        '  a0 = 0.0\n'
        '  a0 = a0 + *r2++ * *r3++\n'
        '  a0 = a0 + *r2++ * *r3++\n'
        '  print a0\n'
        '  bkpt\n'
        '* = 0x1000\n'
        'vec_x:\n'
        '  .float 2.0, 3.0\n'
        'vec_h:\n'
        '  .float 4.0, 5.0\n',
        '23\n',
    ),
    (
        '; CAU Fibonacci loop\n'
        '  r1 = 1\n'
        '  r2 = 1\n'
        '  r10 = 4\n'
        'loop:\n'
        '  r3 = r1 + r2\n'
        '  r1 = r2\n'
        '  r2 = r3\n'
        '  if (r10-- > 0) goto loop\n'
        '  print r3\n'
        '  bkpt\n',
        '13\n',
    ),
    (
        '  r1 = 68\n'
        '  *0xff0000 = r1\n'
        '  r1 = 83\n'
        '  *0xff0000 = r1\n'
        '  r1 = 80\n'
        '  *0xff0000 = r1\n'
        '  bkpt\n',
        'DSP',
    ),
    (
        emit('d0\t"\n__INSERT_TABLE__\nok').replace(D, 'D32'),
        'd0\t"\nD32\nok',
    ),
]

bad = [
    '  unknown_op r1\n',
    '  goto missing_label\n',
    '  .text "unclosed\n',
]


def register(reg):
    reg('dsp3266008', 'qjs', ['--std', '--script', '/tools/exp66008a_dsp32.js'], tests, 'http://www.philpem.me.uk/elec/dsp32/')
