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


def _encode_curio_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        if s.startswith('<nl>', i):
            out.append('{l}nl>')
            i += 4
            continue
        c = s[i]
        o = ord(c)
        if c == '\n':
            out.append('<nl>')
        elif c == '"':
            out.append('{q}')
        elif c == '{':
            out.append('{b}')
        elif o < 32 and c != '\t' or o == 127:
            raise ValueError(f'Curio cannot embed control byte 0x{o:02x}')
        else:
            out.append(c)
        i += 1
    return ''.join(out)


def emit_curio(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    both = left + right
    lines = []
    if '"' in both:
        lines.append('make symbol q\nset q = \'"\'\n')
    if '{' in both:
        lines.append("make symbol b\nset b = '{'\n")
    if '<nl>' in both:
        lines.append("make symbol l\nset l = '<'\n")
    lines.append('print "' + _encode_curio_chunk(left) + D + _encode_curio_chunk(right) + '"\n')
    return _make_source(raw, ''.join(lines), 'curio87017')


wrap = {
    'curio87017': emit_curio,
}


_CURIO_CTRL_1 = """\
# Types, arithmetic, integer division, string concat, interpolation
make whole age
set age = 25
make real score
set score = 91.5
make symbol grade
set grade = 'A'
make string name
set name = "Alice"
make string greeting
set greeting = "Hi " + name + "!"
make whole calc
set calc = (age + 10) * 2 - age % 3 + -1
make whole trunc
set trunc = 7 / 2 * 2
print "{greeting} grade={grade} score={score} calc={calc} trunc={trunc}<nl>"
"""

_CURIO_CTRL_2 = """\
# Conditionals, logic precedence (not, and/&&, or/||), string comparisons
make whole n
set n = 12
make bool strict
set strict = false
make string tag
set tag = "dev"
if n != 0 and n / 2 == 6 or !strict then
    if tag == "dev" && not (n < 10) then
        print "pass1<nl>"
    else
        print "fail1<nl>"
    endif
endif
make bool f
set f = false
if not f == true then
    print "not_prec_ok<nl>"
else
    print "not_prec_bad<nl>"
endif
"""

_CURIO_CTRL_3 = """\
# While loop with continue and break
make whole i
set i = 0
make whole acc
set acc = 0
while i < 10 do
    set i = i + 1
    if i % 2 == 0 then
        continue
    endif
    if i > 7 then
        break
    endif
    set acc = acc + i
endwhile
print "acc={acc} i={i}<nl>"
"""

_CURIO_CTRL_4 = """\
# Repeat loop with expression and real floor count, plus nested if/break
make whole n
set n = 1
make whole total
set total = 0
repeat (n + 2) * 2 times
    set total = total + 1
    if total == 4 then
        break
    endif
endrepeat
make real r
set r = 3.9
repeat r times
    set total = total + 10
endrepeat
print "total={total}<nl>"
"""


SPECS = {
    'curio87017': (
        'Curio',
        'Curio statically typed interpreted language in C (make whole/real/symbol/string/bool, set, print {expr}/<nl>, take, if/else/endif, while/endwhile, repeat/times/endrepeat, break/continue) / CPython WASI',
        'https://github.com/kashyap-devansh/Curio',
        [
            (_CURIO_CTRL_1, 'Hi Alice! grade=A score=91.5 calc=68 trunc=6\n'),
            (_CURIO_CTRL_2, 'pass1\nnot_prec_ok\n'),
            (_CURIO_CTRL_3, 'acc=16 i=9\n'),
            (_CURIO_CTRL_4, 'total=34\n'),
        ],
        [
            'print "{missing}<nl>"\n',
            'make whole x\nset x = "oops"\n',
            'if true then\nprint "unclosed<nl>"\n',
            'break\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87017a.py', k], tests, ref)
