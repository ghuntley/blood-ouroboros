D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def _admiral_quote_chunks(s):
    if not s:
        return []
    chunks = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] != "'":
            j = s.find("'", i)
            if j < 0:
                j = n
            chunks.append("'" + s[i:j] + "'")
            i = j
        else:
            j = s.find('"', i)
            if j < 0:
                j = n
            chunks.append('"' + s[i:j] + '"')
            i = j
    return chunks


def emit_admiral(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dcpu-admiral wrapper requires trailing LF')
    for c in raw:
        o = ord(c)
        if c not in ('\n', '\t') and (o < 32 or o == 127):
            raise ValueError(f'dcpu-admiral strings cannot represent control byte 0x{o:02x}')
    lines = raw[:-1].split('\n')
    out_lines = []
    for ln in lines:
        if D in ln:
            left, right = ln.split(D)
            parts = _admiral_quote_chunks(left) + ["'" + D + "'"] + _admiral_quote_chunks(right)
            out_lines.append('print ' + ' '.join(parts))
        elif ln == '':
            out_lines.append('print')
        else:
            out_lines.append('print ' + ' '.join(_admiral_quote_chunks(ln)))
    prog = '\n'.join(out_lines) + '\n'
    return _make_source(raw, prog, 'admiral89039')


wrap = {
    'admiral89039': emit_admiral,
}


_ADMIRAL_CTRL_1 = """\
loop="while not argv[0].x==argv[0].p: argv[0].step()"
sqrt="st={'p':0,'x':argv[0],'n':argv[0],'step':'me.p=me.x;me.x=(me.x**2+me.n)/(2*me.x)'}; loop(st); return st.x"
print sqrt(81)
print sqrt(81.0)
print 7/3, 7/-3
print 3 * 3.75 / 1.5
'print greet'(greet='Hello World')
"""

_ADMIRAL_CTRL_2 = """\
ship={}
ship.spd=0
ship.accelerate="me.spd+=me.acceleration"
shuttle=ship.create()
shuttle.acceleration=8
shuttle.accelerate()
print shuttle.spd, ship.spd

a=1
b=2
a,b=b,a
print a,b
d={'a':1,'b':2}
for k,v in d:print k, v
"""

_ADMIRAL_CTRL_3 = """\
word = 'Help' + 'A'
print word[0:2] word[2:]
print word[-2:]
print '1,,2'.split(',')
print '1<>2<>3'.split('<>')
print ' 1  2   3  '.split()
print "mi" in "Admiral"
"""

_ADMIRAL_CTRL_4 = """\
x, y = 5, 0
try:
 if y == 0: raise 'DivisionByZero'
 print x / y
except e:
 print e
 print 0
div="return argv[0] / argv[1]"
print div(20, 4)
l1=['Sun','Alpha Centauri',2085,16.7]
del l1[1];
print l1
"""


SPECS = {
    'admiral89039': (
        'dcpu-admiral',
        'DCPU-Admiral Python-inspired language (single-space indent, escape-free strings, callable strings, dict.create()/me prototypes, try/except, print) / CPython WASI',
        'https://github.com/orlof/dcpu-admiral',
        [
            (_ADMIRAL_CTRL_1, '9\n9.0\n2 -2\n7.5\nHello World\n'),
            (_ADMIRAL_CTRL_2, '8 0\n2 1\na 1\nb 2\n'),
            (_ADMIRAL_CTRL_3, "HelpA\npA\n['1', '', '2']\n['1', '2', '3']\n['1', '2', '3']\ntrue\n"),
            (_ADMIRAL_CTRL_4, "DivisionByZero\n0\n5\n['Sun', 2085, 16.7]\n"),
        ],
        [
            'print undefined_admiral_var\n',
            'if true:\n  print "two space indent invalid"\n',
            'print "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (name, desc, ref, tests, neg) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89039a.py', k], tests, ref)
