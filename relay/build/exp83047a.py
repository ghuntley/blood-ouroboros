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


def emit_fratboi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fratboi print wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'NETFLIX\n'
        'IS IT TOO LATE NOW TO SAY SORRY? "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '"\nCHILL\n'
    )
    return _make_source(raw, prog, 'fratboi83047')


def emit_mythology(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mythology print wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'function main () do\n'
        '    print("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '");\n'
        'end\n'
    )
    return _make_source(raw, prog, 'mythology83047')


def emit_notpython(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('not-python PRINT wrapper expects trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'notpython83047')


_FEEFO_STR_ESC = {
    '"': '\\"',
    '\0': '\\0',
    '\n': '\\n',
    '\r': '\\r',
    '\a': '\\a',
}


def _feefo_push_num_empty_queue(n):
    assert 0 <= n <= 127
    if n <= 9:
        return str(n)
    parts = ['0']
    rem = n
    while rem > 0:
        d = min(rem, 9)
        parts.append(str(d) + '+')
        rem -= d
    return ''.join(parts)


def _feefo_emit_left(s):
    out = []
    run = []
    run_chars = 0

    def flush_run():
        nonlocal run_chars
        if run:
            out.append('"' + ''.join(run) + '"' + ('p' * run_chars))
            run.clear()
            run_chars = 0

    for c in s:
        if c in _FEEFO_STR_ESC:
            run.append(_FEEFO_STR_ESC[c])
            run_chars += 1
        elif 32 <= ord(c) < 127 and c != '\\':
            run.append(c)
            run_chars += 1
        else:
            flush_run()
            if c == '\\':
                out.append('99*9+2+p')
            else:
                out.append(_feefo_push_num_empty_queue(ord(c)) + 'p')
    flush_run()
    return ''.join(out)


def _feefo_emit_right_in_str(s):
    out = []
    in_str = True
    for c in s:
        if c in _FEEFO_STR_ESC:
            if not in_str:
                out.append('"')
                in_str = True
            out.append(_FEEFO_STR_ESC[c])
        elif 32 <= ord(c) < 127 and c != '\\':
            if not in_str:
                out.append('"')
                in_str = True
            out.append(c)
        elif ord(c) <= 9:
            if in_str:
                out.append('"')
                in_str = False
            out.append(str(ord(c)))
        else:
            raise ValueError(f'Unsupported char in Feefo right suffix: {c!r}')
    if not in_str:
        out.append('"')
    out.append('\\0"')
    return ''.join(out)


def emit_feefo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_enc = _feefo_emit_left(left)
    right_enc = _feefo_emit_right_in_str(right)
    col_spawn = 1 + len(left_enc)
    row0 = '>' + left_enc + '.V"' + D + right_enc + 'x'
    row1 = (' ' * (col_spawn + 1)) + '>' + (' ' * 20) + '>?Vx'
    row2 = (' ' * (col_spawn + 22)) + '^p<'
    prog = row0 + '\n' + row1 + '\n' + row2 + '\n'
    return _make_source(raw, prog, 'feefo83047')


wrap = {
    'fratboi83047': emit_fratboi,
    'mythology83047': emit_mythology,
    'notpython83047': emit_notpython,
    'feefo83047': emit_feefo,
}


# --- Positive controls & negative checks ---

_FRATBOI_CTRL_1 = """\
NETFLIX
YO x
ASL? 7
YO y
ASL? 3
HEY x
TINDER x
MULTIPLY 6
ADD ME y
DON'T DELETE ME 5
DIVIDE AND CONQUER 2
BYE
IS IT TOO LATE NOW TO SAY SORRY? "Hello Fratboi"
IS IT TOO LATE NOW TO SAY SORRY? x
HEY y
TINDER 17
DON'T LEAVE ME 5
BYE
IS IT TOO LATE NOW TO SAY SORRY? y
CHILL
"""

_FRATBOI_CTRL_2 = """\
NETFLIX
YO a
ASL? 0
YO b
ASL? 1
YO i
ASL? 0
YO nxt
ASL? 0
YO cond
ASL? FINALLY THE TRUTH
STICK AROUND cond
    HEY nxt
    TINDER a
    ADD ME b
    BYE
    HEY a
    TINDER b
    BYE
    HEY b
    TINDER nxt
    BYE
    HEY i
    TINDER i
    ADD ME 1
    BYE
    HEY cond
    TINDER 7
    YOU LIFT? i
    BYE
G2G
IS IT TOO LATE NOW TO SAY SORRY? a
YO flag
ASL? I LIED
PLEASE? flag
    IS IT TOO LATE NOW TO SAY SORRY? "no"
BAE
    IS IT TOO LATE NOW TO SAY SORRY? "yes"
YOU HAVE NO RESPECT FOR ME
CHILL
"""

_FRATBOI_CTRL_3 = """\
LISTEN TO ME VERY CAREFULLY sumSq
MMHMM p
MMHMM q
SMILE MORE
YO rp
ASL? 0
YO rq
ASL? 0
HEY rp
TINDER p
MULTIPLY p
BYE
HEY rq
TINDER q
MULTIPLY q
BYE
HEY rp
TINDER rp
ADD ME rq
BYE
LONG TIME... rp
SRY BBY

LISTEN TO ME VERY CAREFULLY sayTag
MMHMM v
IS IT TOO LATE NOW TO SAY SORRY? v
SRY BBY

NETFLIX
YO res
ASL? 0
GET YOUR ASS HERE res
SNAP sumSq 3 4
SNAP sayTag res
CHILL
"""

_MYTH_CTRL_1 = """\
# Modified README example with modulo and nested loops
function draw_matrix (number size) do
    number n_row = 0;
    while n_row < size do
        number n_col = 0;
        text line = "";
        while n_col < size do
            if modulo(n_col + n_row, 2) is 0 do
                line = line + "X ";
            else
                line = line + "O ";
            end
            n_col = n_col + 1;
        end
        print(line);
        n_row = n_row + 1;
    end
end

function main () do
    draw_matrix(3);
end
"""

_MYTH_CTRL_2 = """\
function gcd (number a, number b) number do
    while b > 0 do
        number r = modulo(a, b);
        a = b;
        b = r;
    end
    return a;
end

function fib (number n) number do
    if n < 2 do
        return n;
    end
    return fib(n - 1) + fib(n - 2);
end

function main () do
    print(gcd(84, 30));
    print(fib(9));
end
"""

_MYTH_CTRL_3 = """\
function greet (text who, number times) text do
    text out = "hi ";
    number i = 0;
    while i < times do
        out = out + who;
        i = i + 1;
    end
    return out;
end

function main () do
    text msg = greet("!", 3);
    if msg is "hi !!!" do
        print(msg);
    else
        print("fail");
    end
end
"""

_NP_CTRL_1 = """\
LET print = 42
LET x = (print + 8) * 2
PRINT "You said " print " -> " x
"""

_NP_CTRL_2 = """\
LET i = 1
LET acc = 0
WHILE i <= 6 {
    IF i % 2 == 0 {
        LET acc = acc + i * i
    }
    LET i = i + 1
}
PRINT "sum_even_sq=" acc
"""

_NP_CTRL_3 = """\
LET n = 5
LET fact = 1
WHILE n > 1 {
    LET fact = fact * n
    LET n = n - 1
}
PRINT "fact=" fact
RETURN 0
PRINT "unreachable"
"""

_FEEFO_CTRL_1 = '>"ok:"ppp67*o" "p99+Hx\n'
_FEEFO_CTRL_2 = (
    '>.V"ABC"RdPoPOx\n'
    '  >         "|"p#Ox\n'
)
_FEEFO_CTRL_3 = (
    '>5>   ?V"\\n"+px\n'
    '  ^-1oD<\n'
)


SPECS = {
    'fratboi83047': (
        'Fratboi',
        'ArnoldC-derived imperative language (NETFLIX/CHILL, YO/ASL?, HEY/TINDER/BYE, PLEASE?/BAE, STICK AROUND/G2G, methods) / CPython WASI',
        'https://github.com/VirenMohindra/Fratboi',
        [
            (_FRATBOI_CTRL_1, 'Hello Fratboi\n20\n2\n'),
            (_FRATBOI_CTRL_2, '13\nyes\n'),
            (_FRATBOI_CTRL_3, '25\n'),
        ],
        [
            'IS IT TOO LATE NOW TO SAY SORRY? "no main"\n',
            'NETFLIX\nYO x\nASL? 10\nHEY x\nTINDER x\nDIVIDE AND CONQUER 0\nBYE\nCHILL\n',
            'NETFLIX\nHEY missing\nTINDER 1\nBYE\nCHILL\n',
            'NETFLIX\nBOGUS KEYWORD\nCHILL\n',
        ],
    ),
    'mythology83047': (
        'Mythology',
        'Type-safe imperative language (function ... do ... end, number/text, while, if/else, modulo, print, return) / CPython WASI',
        'https://github.com/ihavenonickname/Mythology',
        [
            (_MYTH_CTRL_1, 'X O X \nO X O \nX O X \n'),
            (_MYTH_CTRL_2, '6\n34\n'),
            (_MYTH_CTRL_3, 'hi !!!\n'),
        ],
        [
            'function main () do\n    number x = "bad";\nend\n',
            'function helper () do\n    print("no main");\nend\n',
            'function main () do\n    print(modulo(5, 0));\nend\n',
            'function main () do\n    print(undef);\nend\n',
        ],
    ),
    'notpython83047': (
        'not-python',
        'Imperative line-oriented language (PRINT multi-expr, LET, INPUT, IF/WHILE {...}, RETURN, case-sensitive keywords) / CPython WASI',
        'https://github.com/rohittp0/not-python',
        [
            (_NP_CTRL_1, 'You said 42 -> 100\n'),
            (_NP_CTRL_2, 'sum_even_sq=56\n'),
            (_NP_CTRL_3, 'fact=120\n'),
        ],
        [
            'LET PRINT = 1\n',
            '# comments unsupported\nPRINT "hi"\n',
            'RETURN 1\n',
            'PRINT missing_var\n',
        ],
    ),
    'feefo83047': (
        'Feefo',
        '2D multi-threaded queue-based esolang (><V^, .>/<., !/?, "..." escapes, p/P/o/O/h/H, +-*/%, #/r/R/d/D, x) / QuickJS WASI',
        'https://github.com/CdRGit/Feefo',
        [
            (_FEEFO_CTRL_1, 'ok:42 12\n'),
            (_FEEFO_CTRL_2, 'B\n65C\n67\n|0\n'),
            (_FEEFO_CTRL_3, '54321\n'),
        ],
        [
            '>Zx\n',
            '>"\\q"x\n',
            '>px\n',
            '>"hi"p\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        if k == 'feefo83047':
            reg(k, 'qjs', ['--std', '--script', f'/tools/exp83047a_{k}.js'], tests, ref)
        else:
            reg(k, 'python', ['-B', '/tools/exp83047a.py', k], tests, ref)
