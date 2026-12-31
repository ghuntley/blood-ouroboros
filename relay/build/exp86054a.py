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


def _data_bytes_stmt(s):
    return 'data(byte,' + ','.join(str(ord(ch)) for ch in s) + ')'


def emit_rpasm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    data_lines = ['.data']
    text_lines = ['.text', 'global(_start)', ':_start']

    if left:
        data_lines.append(':a ' + _data_bytes_stmt(left))
    data_lines.append(':b "' + D + '"')
    if right:
        data_lines.append(':c ' + _data_bytes_stmt(right))
    data_lines.append(':d')

    if left:
        text_lines.append('1 1 $a $b $a - syscall(4) ?1')
    if right:
        text_lines.append('1 1 $b $c $b - 1 - syscall(4) ?1')
        text_lines.append('1 1 $c $d $c - syscall(4) ?1')
    else:
        text_lines.append('1 1 $b $d $b - 1 - syscall(4) ?1')
    text_lines.append('60 0 syscall(2)')

    prog = '\n'.join(data_lines + text_lines) + '\n'
    return _make_source(raw, prog, 'rpasm86054')


wrap = {
    'rpasm86054': emit_rpasm,
}


# --- Positive controls & negative checks ---

_RPASM_CTRL_1 = """\
; Test byte/word/dword/qword loads, stack copy/swap/drop, @0 address, and syscall(4)
.data
:vals data(byte, 65) data(word, 0x0102) data(dword, 100000) data(qword, 10000000000)
:ok "OK!"
:ok_end
:nl data(byte, 10)
.text
global(_start)
:_start
$vals #byte
$vals 1 + #word
$vals 3 + #dword
$vals 7 + #qword
:3
$0
1 1 @2 1 syscall(4) ?1
?1
+ + +
10000100323 ==
jmpif(good)
60 1 syscall(2)
:good
1 1 $ok $ok_end $ok - 1 - syscall(4) ?1
1 1 $nl 1 syscall(4) ?1
60 0 syscall(2)
"""

_RPASM_CTRL_2 = """\
; Iterative Fibonacci(10)=55 printed via @0 stack buffer
.data
:nl data(byte, 10)
.text
global(_start)
:_start
10 0 1
:fib_loop
$2 0 ==
jmpif(fib_done)
$2 1 -
$1
$3 $1 +
:3
:1
:4
:2
:5
?3
jmp(fib_loop)
:fib_done
; stack: [0, 55, 89]; compute tens and units of 55
$1
0
:div_loop
$1 9 -
; wait for quotient: subtract 10 while >= 10 using != checks
?1
$1 0 == jmpif(print_digits)
$1 1 == jmpif(print_digits)
$1 2 == jmpif(print_digits)
$1 3 == jmpif(print_digits)
$1 4 == jmpif(print_digits)
$1 5 == jmpif(print_digits)
$1 6 == jmpif(print_digits)
$1 7 == jmpif(print_digits)
$1 8 == jmpif(print_digits)
$1 9 == jmpif(print_digits)
$1 10 -
$1 1 +
:2
?1
:1
jmp(div_loop)
:print_digits
; stack: [..., units, tens]
48 +
1 1 @2 1 syscall(4) ?1
?1
48 +
1 1 @2 1 syscall(4) ?1
?1
1 1 $nl 1 syscall(4) ?1
60 0 syscall(2)
"""

_RPASM_CTRL_3 = """\
; Recursive triangular sum call(tri, 1) using args(1) and return()
.text
global(_start)
:tri
args(1)
$0 0 ==
jmpif(tri_base)
$0 1 -
call(tri, 1)
+
return()
:tri_base
?1
0
return()

:_start
11 call(tri, 1)
1 1 @2 1 syscall(4) ?1
?1
12 call(tri, 1)
1 1 @2 1 syscall(4) ?1
?1
13 call(tri, 1)
1 1 @2 1 syscall(4) ?1
?1
10
1 1 @2 1 syscall(4) ?1
?1
60 0 syscall(2)
"""

_RPASM_CTRL_4 = """\
; Multi-argument call(check3, 3), .rodata string, != branching, and top-level main return()
.rodata
:msg "rpasm:42"
:msg_end
:nl data(byte, 10)
.text
global(main)
:check3
args(3)
:2
:1
+
:1
-
return()

:main
30 25 13 call(check3, 3)
41 !=
jmpif(pass)
1 return()
:pass
1 1 $msg $msg_end $msg - 1 - syscall(4) ?1
1 1 $nl 1 syscall(4) ?1
0 return()
"""


SPECS = {
    'rpasm86054': (
        'rpasm',
        'Reverse Polish Assembly x86_64 RPN-assembly language (byte..qword, $<num>/@<num>/?<num>/:<num>/#<type>, .<id>/:<id>/$<id>, ==/!=/+/-, global/data/call/syscall/jmp/jmpif/args/return) / CPython WASI',
        'https://github.com/5Avian/rpasm',
        [
            (_RPASM_CTRL_1, 'AOK!\n'),
            (_RPASM_CTRL_2, '55\n'),
            (_RPASM_CTRL_3, 'BN[\n'),
            (_RPASM_CTRL_4, 'rpasm:42\n'),
        ],
        [
            '.text\nglobal(_start)\n:_start\n+\n60 0 syscall(2)\n',
            '.text\nglobal(_start)\n:_start\njmp(missing_label)\n',
            '.data\n:s "unterminated\n.text\n:_start\n60 0 syscall(2)\n',
            '.text\nglobal(_start)\n:_start\n1 1 999 5 syscall(4)\n60 0 syscall(2)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86054a.py', k], tests, ref)
