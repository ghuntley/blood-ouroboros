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


def _escape_c_double(s):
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
        elif o < 32 or o == 127:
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


def emit_cabsi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '10 PUSH "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '20 PRINT\n'
        '30 EXIT\n'
    )
    return _make_source(raw, prog, 'cabsi85017')


def emit_neal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('neal wrapper requires trailing LF')
    lines = []
    for ln in raw[:-1].split('\n'):
        if D in ln:
            left, right = ln.split(D)
            lines.append('print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"')
        else:
            lines.append('print "' + _escape_c_double(ln) + '"')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'neal85017')


def emit_shellasm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ShellAssembly wrapper requires trailing LF')
    out_lines = []
    for ln in raw[:-1].split('\n'):
        if ln == '<<':
            out_lines.append('>> <<')
            out_lines.append('PRINT')
        elif ln.startswith('$') or D in ln:
            out_lines.append('$_t ' + ln)
            out_lines.append('>> $_t')
            out_lines.append('PRINT')
        else:
            out_lines.append('>> ' + ln)
            out_lines.append('PRINT')
    prog = '\n'.join(out_lines) + '\n'
    return _make_source(raw, prog, 'shellasm85017')


wrap = {
    'cabsi85017': emit_cabsi,
    'neal85017': emit_neal,
    'shellasm85017': emit_shellasm,
}


# --- Positive controls & negative checks ---

_CABSI_CTRL_1 = """\
10  REM Fibonacci program computing F(8)
20  PUSH 0
30  PUSH 1
40  PUSH 8
60  JNP 150
70  DEC      REM [3, 5, N-1]
80  ROT      REM [5, N, 3]
90  ROT      REM [N, 3, 5]
100 DUP      REM [N, 3, 5, 5]
110 ROT      REM [N, 5, 5, 3]
120 ADD      REM [N, 5, 8]
130 ROT      REM [5, 8, N]
140 GOTO 60
150 POP
160 POP
170 PRINT
180 EXIT
"""

_CABSI_CTRL_2 = """\
10 PUSH 17, 5
20 DIVMOD
30 YEET
40 MAKES
50 PUSH "q="
60 SWAP
70 ADD
80 PUSH ",r="
90 ADD
100 YOINK
110 MAKES
120 ADD
130 PRINT
140 EXIT
"""

_CABSI_CTRL_3 = """\
10 PUSH 4
20 GOSUB 100
30 MAKES
40 PUSH "sq="
50 SWAP
60 ADD
70 PRINT
80 EXIT
100 DUP
110 MUL
120 RETURN
"""

_CABSI_CTRL_4 = """\
10 PUSH null
20 JNL 50
30 PUSH "bad"
40 EXIT
50 PUSH 10, 20, 30
60 PUSH @2
70 PUSH $3
80 ADD
90 MAKES
100 PRINT
110 POP
120 POP
130 PUSH 9, 4
140 MORE
150 JP 170
160 EXIT
170 POP
180 PUSH "ok"
190 PRINT
200 EXIT
"""

_NEAL_CTRL_1 = """\
func factorial(n) {
    if (n <= 1) {
        return 1
    }
    return n * factorial(n - 1)
}

print factorial(6)
"""

_NEAL_CTRL_2 = """\
var n = 60
var prime_factors = []

for (var x = 2; x <= n; x = x + 1) {
    if (n % x == 0) {
        var prime = true
        for (var y = 2; y * y <= x; y = y + 1) {
            if (x % y == 0) {
                prime = false
                break
            }
        }
        if (prime) {
            append(prime_factors, x)
        }
    }
}

print sort(prime_factors)
"""

_NEAL_CTRL_3 = """\
func hanoi(num_disk, start_peg, end_peg) {
    if (num_disk > 0) {
        hanoi(num_disk - 1, start_peg, 6 - start_peg - end_peg)
        print 'Move disk ' + to_string(num_disk) + ': ' + to_string(start_peg) + ' -> ' + to_string(end_peg)
        hanoi(num_disk - 1, 6 - start_peg - end_peg, end_peg)
    }
}

hanoi(3, 1, 3)
"""

_NEAL_CTRL_4 = """\
func make_acc(start) {
    var total = start
    func add_more(v) {
        total = total + v
        return total
    }
    return add_more
}

var acc = make_acc(10)
var d = {"a": acc(5), "b": acc(to_number("7"))}
print to_string(d["a"]) + ":" + to_string(d["b"]) + ":" + to_string(len(d))
"""

_SHELLASM_CTRL_1 = """\
>> 5
>> 3
ADD
PRINT
>> 10
>> 4
SUB
PRINT
>> 5
>> 2
DIV
PRINT
>> 6
>> 7
MOL
PRINT
"""

_SHELLASM_CTRL_2 = """\
$counter 0
#loop
>> $counter
PRINT
>> $counter
>> 1
ADD
$counter <<
>> $counter
>> 5
JL loop
"""

_SHELLASM_CTRL_3 = """\
$x 6
CALL square
PRINT
>> 99
>> 99
JE same
>> fail
PRINT
#same
>> matched
PRINT
>> 1
>> 1
JE done
#square
>> $x
>> $x
MOL
JB
#done
"""

_SHELLASM_CTRL_4 = """\
>> 12
>> 4
JG greater
>> no
PRINT
#greater
>> yes
PRINT
>> 3
>> 8
ADD
$sum <<
>> $sum
PRINT
"""


SPECS = {
    'cabsi85017': (
        'Cabsi',
        'Stack-based BASIC analogue (PUSH/POP/ROT/DUP/YEET/YOINK/@N/$N/ADD..DIVMOD/EQ..MOREEQ/GOTO/JP..JZ/GOSUB/RETURN/PRINT) / CPython WASI',
        'https://github.com/ConorOBrien-Foxx/Cabsi',
        [
            (_CABSI_CTRL_1, '21'),
            (_CABSI_CTRL_2, 'q=3,r=2'),
            (_CABSI_CTRL_3, 'sq=16'),
            (_CABSI_CTRL_4, '40ok'),
        ],
        [
            '10 POP\n20 EXIT\n',
            '10 GOTO 999\n',
            '10 PUSH 5, 0\n20 DIV\n30 EXIT\n',
            '10 BOGUS\n',
        ],
    ),
    'neal85017': (
        'neal',
        'NEAL tree-walk language (func/var/if-else/for/while/break/return/lists/dicts/closures/to_number/to_string/append/sort/print) / CPython WASI',
        'https://github.com/tkburis/neal',
        [
            (_NEAL_CTRL_1, '720\n'),
            (_NEAL_CTRL_2, '[2, 3, 5]\n'),
            (
                _NEAL_CTRL_3,
                'Move disk 1: 1 -> 3\n'
                'Move disk 2: 1 -> 2\n'
                'Move disk 1: 3 -> 2\n'
                'Move disk 3: 1 -> 3\n'
                'Move disk 1: 2 -> 1\n'
                'Move disk 2: 2 -> 3\n'
                'Move disk 1: 1 -> 3\n',
            ),
            (_NEAL_CTRL_4, '15:22:2\n'),
        ],
        [
            'print missing_var\n',
            'print 10 / 0\n',
            'func bad( { }\n',
        ],
    ),
    'shellasm85017': (
        'ShellAssembly',
        'Shell Assembly stack-based assembly/Forth-like language (>>/$var/<</ADD/SUB/DIV/MOL/#label/JE/JL/JG/CALL/JB/READ/PRINT) / CPython WASI',
        'https://github.com/alexbornovo-svg/ShellAssembly',
        [
            (_SHELLASM_CTRL_1, '8\n6\n2.5\n42\n'),
            (_SHELLASM_CTRL_2, '0\n1\n2\n3\n4\n'),
            (_SHELLASM_CTRL_3, '36\nmatched\n'),
            (_SHELLASM_CTRL_4, 'yes\n11\n'),
        ],
        [
            'PRINT\n',
            '>> $missing\nPRINT\n',
            'CALL nope\n',
            '>> 4\n>> 0\nDIV\nPRINT\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85017a.py', k], tests, ref)
