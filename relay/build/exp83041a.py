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


def _encode_vb_expr_parts(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('"' + ''.join(buf) + '"')
            buf.clear()

    for c in s:
        o = ord(c)
        if o < 32 or o == 127:
            flush()
            if c == '\n':
                parts.append('vbLf')
            elif c == '\r':
                parts.append('vbCr')
            elif c == '\t':
                parts.append('vbTab')
            else:
                parts.append(f'Chr({o})')
        elif c == '"':
            buf.append('""')
        else:
            buf.append(c)
    flush()
    return parts


def emit_binaryc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if right.endswith('\n'):
        parts = _encode_vb_expr_parts(left) + ['"' + D + '"'] + _encode_vb_expr_parts(right[:-1])
        stmt = '0100(' + ' & '.join(parts) + ')'
    else:
        parts = _encode_vb_expr_parts(left) + ['"' + D + '"'] + _encode_vb_expr_parts(right)
        stmt = 'Console.Write(' + ' & '.join(parts) + ')'
    prog = f'0000 0011\n0010 0011()\n{stmt}\n0001 0010\n0001 0000\n'
    return _make_source(raw, prog, 'binaryc83041')


wrap = {
    'binaryc83041': emit_binaryc,
}


_BINARYC_CTRL_1 = """\
1100 1101
0000 0011
0010 0011()
0100("Hello World")
0001 0010
0001 0000
"""

_BINARYC_CTRL_2 = """\
0000 App
0010 0011(1011 1001 1010())
0110 s 1001 Integer = 0
0110 i 1001 Integer = 1
1110 i = 1 To 6
    s += i
Next i
0110 a 1001 Integer = 84
0110 b 1001 Integer = 30
1111 b <> 0
    0110 t 1001 Integer = a Mod b
    a = b
    b = t
0001 1111
0100("sum=" & s & ",gcd=" & a)
0001 0010
0001 0000
"""

_BINARYC_CTRL_3 = """\
0000 FibMod
0111 Fib(n 1001 Integer) 1001 Integer
    If n <= 1 Then
        1000 n
    Else
        1000 Fib(n - 1) + Fib(n - 2)
    0001 If
0001 0111
0111 Tag(v 1001 Integer) 1001 1010
    If v > 20 Then
        1000 "big:" & v
    ElseIf v = 20 Then
        1000 "eq:" & v
    Else
        1000 "small:" & v
    0001 If
0001 0111
0010 0011()
    0100(Tag(Fib(8)))
0001 0010
0001 0000
"""

_BINARYC_CTRL_4 = """\
0000 ExprMod
0010 0011()
    0110 v 1001 Integer = 2 ^ 4 + 17 \\ 3 - 5
    0110 flag 1001 Boolean = (v = 16) AndAlso Not (v < 10)
    0100("v=" & v & ",ok=" & flag & ",ch=" & Chr(65 + 2) & ",len=" & Len("BinaryC"))
0001 0010
0001 0000
"""


SPECS = {
    'binaryc83041': (
        'BinaryC',
        '4-bit binary-keyword VB esolang (0000 Module/0001 End/0010 Sub/0011 Main/0100 WriteLine/0110 Dim/0111 Function/1000 Return/1110 For/1111 While) / CPython WASI',
        'https://github.com/technetium-inc/BinaryC',
        [
            (_BINARYC_CTRL_1, 'Hello World\n'),
            (_BINARYC_CTRL_2, 'sum=21,gcd=6\n'),
            (_BINARYC_CTRL_3, 'big:21\n'),
            (_BINARYC_CTRL_4, 'v=16,ok=True,ch=C,len=7\n'),
        ],
        [
            'Module Main\nSub Main()\nConsole.WriteLine("hi")\nEnd Sub\nEnd Module\n',
            '0000 0011\n0010 0011()\nDim x As String = "hi"\n0100(x)\n0001 0010\n0001 0000\n',
            '0000 0011\n0010 0011()\n0100("x")\n0001 0010\n',
            '0000 0011\n0010 0011()\n0100(10 \\ 0)\n0001 0010\n0001 0000\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83041a.py', k], tests, ref)
