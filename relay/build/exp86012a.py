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


def _emit_paxix_segment(seg, parts):
    # Split segment on '"' and '\n' without touching D
    i = 0
    n = len(seg)
    while i < n:
        c = seg[i]
        if c == '\n':
            parts.append('line;')
            i += 1
        elif c == '"':
            parts.append('writestr(q);')
            i += 1
        else:
            j = i
            while j < n and seg[j] != '"' and seg[j] != '\n':
                j += 1
            parts.append('writestr("' + seg[i:j] + '");')
            i = j


def emit_paxix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    uses_quote = ('"' in left) or ('"' in right)
    parts = []
    if uses_quote:
        parts.append('array 2 q;\nproc main()\nq[0]=34;q[1]=0;\n')
    else:
        parts.append('proc main()\n')

    # Check if left ends mid-string and right starts mid-string so D stays contiguous inside one writestr("...")
    l_tail_start = max(left.rfind('"'), left.rfind('\n')) + 1
    r_head_end = len(right)
    for idx, ch in enumerate(right):
        if ch in ('"', '\n'):
            r_head_end = idx
            break

    _emit_paxix_segment(left[:l_tail_start], parts)
    parts.append('writestr("' + left[l_tail_start:] + D + right[:r_head_end] + '");')
    _emit_paxix_segment(right[r_head_end:], parts)
    parts.append('\nendproc\n')

    prog = ''.join(parts)
    return _make_source(raw, prog, 'paxi86012')


def emit_schonfinkel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'PT"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'schonfinkel86012')


wrap = {
    'paxi86012': emit_paxix,
    'schonfinkel86012': emit_schonfinkel,
}


# --- Positive controls & negative checks ---

_PAXIX_CTRL_1 = """\
// Global array, char literals, and README letter-counting example
array 12 instr;

proc is_letter(ch)
    if (ch >= 'a') and (ch <= 'z') or (ch >= 'A') and (ch <= 'Z')
        retval 1;
    else
        retval 0;
    endif;
endproc

proc main()
    var i, count;
    instr[0] = 'P'; instr[1] = 'a'; instr[2] = 'x'; instr[3] = 'i';
    instr[4] = ' '; instr[5] = '7'; instr[6] = '!'; instr[7] = 0;
    count = 0;
    i = 0;
    while (i < 12) and (instr[i] # 0)
        if is_letter(instr[i]) = 1
            count = count + 1;
        endif;
        i = i + 1;
    endwhile;
    writestr(instr); writestr(":"); write(count); line;
endproc
"""

_PAXIX_CTRL_2 = """\
// Recursion, retval without early return, and do..endo while
proc fact(n)
    if n <= 1
        retval 1;
    else
        retval n * fact(n - 1);
    endif;
endproc

proc sum_step(a, b)
    retval a + b;
    retval a + b + 10; // overrides previous retval before endproc
endproc

proc main()
    var k;
    k = 1;
    do
        write(k); writestr(",");
        k = k + 1;
    endo while k <= 3;
    write(fact(5)); writestr(":"); write(sum_step(2, 3)); line;
endproc
"""

_PAXIX_CTRL_3 = """\
// Relational operators (<, <=, >, >=, =, #), not, and signed integer math
var g;

proc main()
    var x, y;
    g = -12;
    x = g / 5 + 3 * 3;
    y = 10;
    if not (x = y) and (x # 0) and (x <= 10) and (y > 5) and (y >= 10) and (x < y)
        write(x); writestr("|"); write(y - x); line;
    else
        writestr("fail"); line;
    endif;
endproc
"""

_PAXIX_CTRL_4 = """\
// Non-forward procedure call chain and zero-terminated ASCII buffer
array 6 buf;

proc emit_code(idx, ch)
    buf[idx] = ch;
    retval idx + 1;
endproc

proc fill_word()
    var p;
    p = emit_code(0, 'O');
    p = emit_code(p, 'K');
    p = emit_code(p, 0);
    retval p;
endproc

proc main()
    var n;
    n = fill_word();
    writestr(buf); writestr("="); write(n); line;
endproc
"""

_SCHONFINKEL_CTRL_1 = """\
-- Local bindings, omitted whitespace (La), backtick infix, and descending range
{x=3,y=1.5}x/y
a=[1..9]
La
y=["one","two","three"]
", "`Uy
[9..1]
"""

_SCHONFINKEL_CTRL_2 = """\
{- Recursive multi-clause pattern matching and lazy infinite primes (PR) -}
fib 0=0
fib 1=1
fib n=fib(n+(-1))+fib(n+(-2))
fib 7
K 6 PR
CV 4
CU 2
"""

_SCHONFINKEL_CTRL_3 = """\
-- Automatic EOL bracket closing, list comprehension, tuple section, builtins
dbl=(*2
dbl 21
[x*x|x<-[1..6],EV x]
(1, , 3) 2
S[5,2,4,1,3]
EO 'a' "abracadabra"
MI(+)[10,20,30]
"""

_SCHONFINKEL_CTRL_4 = """\
-- Chained IO actions (PT, PS, P) and numeric/string builtins
PT"hi:"
PS(R"cba")
P(GD 42 30)
X(+)0(A PN[1..12])
"""


SPECS = {
    'paxi86012': (
        'paxix',
        'Paxi imperative procedural language (var/array, non-forward proc/endproc, retval, if/else/endif, while/endwhile, do/endo while, writestr/write/line) / CPython WASI',
        'https://github.com/carl-walker/paxix',
        [
            (_PAXIX_CTRL_1, 'Paxi 7!:4\n'),
            (_PAXIX_CTRL_2, '1,2,3,120:15\n'),
            (_PAXIX_CTRL_3, '7|3\n'),
            (_PAXIX_CTRL_4, 'OK=3\n'),
        ],
        [
            'proc main() foo(); endproc proc foo() write(1); endproc\n',
            'proc main() var x; x = 1 / 0; endproc\n',
            'proc main() write(undeclared); endproc\n',
        ],
    ),
    'schonfinkel86012': (
        'schonfinkel',
        'Schönfinkel pure functional lazily-evaluated golfing language ({...} bindings, top-level/naked IO+show, ASCII 1-2 letter builtins, ranges, comprehensions, EOL bracket auto-close) / CPython WASI',
        'https://github.com/AugmentedFifth/schonfinkel',
        [
            (_SCHONFINKEL_CTRL_1, '2.0\n9\n"one, two, three"\n[9,8,7,6,5,4,3,2,1]\n'),
            (_SCHONFINKEL_CTRL_2, '13\n[2,3,5,7,11,13]\n[1,2,3,4]\n[0,1,2]\n'),
            (_SCHONFINKEL_CTRL_3, '42\n[4,16,36]\n(1,2,3)\n[1,2,3,4,5]\n5\n[10,21,32]\n'),
            (_SCHONFINKEL_CTRL_4, 'hi:abc\n6\n28\n'),
        ],
        [
            'undefinedvar + 1\n',
            '"abc" + 1\n',
            '1 / 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86012a.py', k], tests, ref)
