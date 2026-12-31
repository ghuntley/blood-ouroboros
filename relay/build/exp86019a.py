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


def _escape_mempeek_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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


def emit_mempeek(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_mempeek_str(left) + D + _escape_mempeek_str(right) + '" noendl\n'
    return _make_source(raw, prog, 'mempeek86019')


wrap = {
    'mempeek86019': emit_mempeek,
}

_MEMPEEK_CTRL_1 = """\
# Definition constants, derived registers, map/poke/peek, print modifiers
def UART0 0x1000
def UART0.DATA 0x0
def UART0.REGS:32{4} 0x10
def UART1 0x2000 from UART0
map UART0 64
map UART1 64
poke:32 UART0.REGS{2} 0x12345678
poke:32 UART0.REGS{2} 0x00ff0000 mask 0x00ff0000
poke:8 UART1.DATA 0x41
v := peek:32(UART0.REGS{2})
c := peek:8(UART1.DATA)
print hex v " " dec c " " bin:8 0x5
"""

_MEMPEEK_CTRL_2 = """\
# Loops, break, signed arithmetic & signed comparisons
sum := 0
for i from 10 to 2 step -2 do
    if i == 4 then break
    sum := sum + i
endfor
x := -17
q := x -/ 5
r := x -% 5
ok := (q -< 0) && (1 ^^ 0)
print neg sum " " q " " r " " dec (ok & 1)
"""

_MEMPEEK_CTRL_3 = """\
# Subroutines, static/global, variadic args, arrays by reference, string builtins
g := 100
deffunc bump(x)
    global g
    static acc := 10
    acc := acc + x
    return := acc + g
endfunc
deffunc[] tag_sum(...)
    s := 0
    for i from 0 to args{?} - 1 do s := s + args{i}
    return[] := strcat("sum=", int2str(s))
endfunc
defproc set_elem a[] idx val
    a[idx] := val
endproc
a1 := bump(5)
a2 := bump(7)
arr[] := [1, 2, 3]
dim arr[4]
set_elem arr[] 3 (a1 + a2)
msg[] := tag_sum(arr[0], arr[1], arr[2], arr[3])
print dec arr[?] " " arr[3] " " string msg[] " " dec strlen(msg[])
"""

_MEMPEEK_CTRL_4 = """\
# IEEE 754 float ops, tokenize/gettoken/strcmp, while loop
a := int2float(9)
b := fadd(fsqrt(a), 1.5)
c := fmul(b, 2.0)
n := tokenize("alpha,beta,gamma", ",")
t1[] := gettoken(1)
k := 0
while k < 3 do
    k := k + 1
endwhile
print float c " " dec n " " string t1[] " " dec strcmp(t1[], "beta") " " k
"""

SPECS = {
    'mempeek86019': (
        'mempeek',
        'Standalone 64-bit embedded/memory scripting language (def registers, map/peek/poke, 64-bit signed/unsigned ops, IEEE 754 floats, arrays, C-strings, functions/procedures) / CPython WASI',
        'https://github.com/hammelm/mempeek',
        [
            (_MEMPEEK_CTRL_1, '0x12ff5678 65 0b101\n'),
            (_MEMPEEK_CTRL_2, '24 -3 -2 1\n'),
            (_MEMPEEK_CTRL_3, '4 237 sum=243 7\n'),
            (_MEMPEEK_CTRL_4, '9 3 beta 1 3\n'),
        ],
        [
            'def X 10\nX := 20\nprint dec X\n',
            'x := 1\nif x then\n    def Y 2\nendif\nprint dec x\n',
            'v := peek:32(0xdeadbeef)\nprint hex v\n',
            'x := 10 / 0\nprint dec x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86019a.py', k], tests, ref)
