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


def emit_nllang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nllang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'hoi\n  zeg "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\ndoei\n'
    return _make_source(raw, prog, 'nllang85030')


def emit_pplusplus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'function int main()\n'
        'begin\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        'end\n'
    )
    return _make_source(raw, prog, 'pplusplus85030')


def emit_patroclus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Patroclus wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'patroclus85030')


def emit_pyrhish(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pyRhish wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'rhish.say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pyrhish85030')


wrap = {
    'nllang85030': emit_nllang,
    'pplusplus85030': emit_pplusplus,
    'patroclus85030': emit_patroclus,
    'pyrhish85030': emit_pyrhish,
}


# --- Positive controls ---

_NLLANG_CTRL_1 = """\
Ignored header outside block
hoi
  // Variables, scoping, and built-in printing
  stel x = 10;
  {
    stel x = 99;
    zeg x;
  }
  zeg x, 'ok', niets, waar, onwaar;
doei
Ignored footer
"""

_NLLANG_CTRL_2 = """\
hoi
  /* Recursive functions and conditionals */
  taak faculteit(n) {
    als (n <= 1) {
      geef 1;
    }
    geef n * faculteit(n - 1);
  }
  stel score = 75;
  als (score >= 90) {
    zeg "Uitstekend!";
  } anders als (score >= 70) {
    zeg "Goed:" + tekst(faculteit(6));
  } anders {
    zeg "Onvoldoende";
  }
doei
"""

_NLLANG_CTRL_3 = """\
hoi
  // While loop with verder/stop and compound assignment
  stel i = 0, sum = 0;
  zolang (i < 10) {
    i += 1;
    als (i % 2 == 0) {
      verder;
    }
    als (i == 9) {
      stop;
    }
    sum += i;
  }
  zeg "odd_sum=" + tekst(sum);
doei
"""

_NLLANG_CTRL_4 = """\
hoi
  // Lists, duw, pop, lengte, and voor elk loop
  stel xs = [1, 2, 3];
  xs[1] = 99;
  xs = duw(xs, 4);
  xs = pop(xs);
  stel total = 0;
  voor elk v in xs {
    total += v;
  }
  zeg lengte(xs), total, niet onwaar;
doei
"""

_PPLUSPLUS_CTRL_1 = """\
# Recursive fibonacci function
function int fib(int n)
begin
    if (n <= 1)
    begin
        return n;
    end
    return fib(n - 1) + fib(n - 2);
end

function int main()
begin
    printf("fib(8)=%d\\n", fib(8));
    return 0;
end
"""

_PPLUSPLUS_CTRL_2 = """\
# Loops (for, while, do-while) and conditionals
function int main()
begin
    int sum = 0;
    int i;
    for (i = 1; i <= 5; i = i + 1)
    begin
        sum = sum + i;
    end
    int k = 1;
    do
    begin
        sum = sum + k;
        k = k + 1;
    end
    while (k <= 3);
    if (sum == 21 and not false)
    begin
        printf("ok:%d\\n", sum);
    end
    else
    begin
        printf("bad\\n");
    end
    return 0;
end
"""

_PPLUSPLUS_CTRL_3 = """\
# Records (structs), arrays, and sizeof
record Pair
    int a;
    int b;
end record;

function int main()
begin
    Pair p;
    p.a = 12;
    p.b = 30;
    int arr[3] = {4, 5, 6};
    printf("%d,%d,%d\\n", p.a + p.b, arr[1], sizeof(int));
    return 0;
end
"""

_PPLUSPLUS_CTRL_4 = """\
# Bitwise and arithmetic operators with global variable
int g = 7;

function int main()
begin
    int x = (g * 3 + 4) % 10;
    int y = 6 & 3;
    int z = 6 | 1;
    printf("x=%d,y=%d,z=%d\\n", x, y, z);
    return 0;
end
"""

_PATROCLUS_CTRL_1 = """\
# Arithmetic, power, comparisons, and string concat
VAR A = "QWERTY" + "ASDF"
PRINT(A)
PRINT(1 + 8 - 6)
PRINT(7 ^ 2 / 2)
PRINT(4 <= 8 AND 19 != 22)
"""

_PATROCLUS_CTRL_2 = """\
# Single-line FOR and WHILE loops with VAR updates
VAR SUM = 0
FOR E = 1 TO 6 THEN VAR SUM = SUM + E
VAR Q = 1
WHILE Q < 16 THEN VAR Q = Q * 2
PRINT("sum=" + PRINT_RET(SUM) + ",q=" + PRINT_RET(Q))
"""

_PATROCLUS_CTRL_3 = """\
# Conditionals (IF / ELIF / ELSE) and type predicates
VAR B = 10; VAR A = 8
VAR MSG = IF A > B THEN "A_gt" ELIF A = B THEN "eq" ELSE "B_gt"
PRINT(MSG)
PRINT(IS_NUM(B) + IS_STR(MSG) + FALSE + TRUE)
"""

_PATROCLUS_CTRL_4 = """\
# Lists, APPEND, POP, EXTEND, and LEN
VAR XS = [10, 20]
APPEND(XS, 30)
EXTEND(XS, [40, 50])
VAR LAST = POP(XS)
PRINT(LEN(XS))
PRINT(LAST)
"""

_PYRHISH_CTRL_1 = """\
x = 10
y = 25
name = "Alice"
rhish.say("Hi", name, x + y * 2)
"""

_PYRHISH_CTRL_2 = """\
age = 21
rhish check age >= 21
ha : rhish.say("adult", age - 18)
na : rhish.say("minor")
"""

_PYRHISH_CTRL_3 = """\
score = 12
rhish check score > 20
ha : rhish whisper high
na : rhish whisper low:
rhish.say(score * 3 / 2)
"""

_PYRHISH_CTRL_4 = """\
a = "foo" + '_' + 'bar'
b = (8 + 4) * 3 - 5
rhish.say(a, b)
"""


SPECS = {
    'nllang85030': (
        'nllang',
        'NLLang Dutch-keyword imperative language (hoi..doei, stel, zeg, als/anders, zolang, voor elk, taak/geef, lists) / CPython WASI',
        'https://github.com/aagjalpankaj/nllang',
        [
            (_NLLANG_CTRL_1, '99\n10 ok niets waar onwaar\n'),
            (_NLLANG_CTRL_2, 'Goed:720\n'),
            (_NLLANG_CTRL_3, 'odd_sum=16\n'),
            (_NLLANG_CTRL_4, '3 103 waar\n'),
        ],
        [
            'zeg "missing hoi/doei";\n',
            'hoi stel x = 1; zeg y; doei\n',
            'hoi als (waar) { zeg 1; doei\n',
        ],
    ),
    'pplusplus85030': (
        'ppluspluscompiler',
        'P++ statically-typed imperative language (function/begin-end, record/end record, for/while/do-while, if/else, printf/scanf) / CPython WASI',
        'https://github.com/noyzzz/ppluspluscompiler',
        [
            (_PPLUSPLUS_CTRL_1, 'fib(8)=21\n'),
            (_PPLUSPLUS_CTRL_2, 'ok:21\n'),
            (_PPLUSPLUS_CTRL_3, '42,5,4\n'),
            (_PPLUSPLUS_CTRL_4, 'x=5,y=2,z=7\n'),
        ],
        [
            'function int f() begin return 1; end\n',
            'function int main() begin printf("%d", missing); end\n',
            'function int main() begin int x = 1;\n',
        ],
    ),
    'patroclus85030': (
        'Patroclus',
        'Patroclus interpreted language (VAR, IF/ELIF/ELSE, FOR..TO..THEN, WHILE..THEN, lists, PRINT/PRINT_RET, ^/AND/OR) / CPython WASI',
        'https://github.com/FerdosiaEngine/Patroclus',
        [
            (_PATROCLUS_CTRL_1, 'QWERTYASDF\n3\n24.5\n1\n'),
            (_PATROCLUS_CTRL_2, 'sum=15,q=16\n'),
            (_PATROCLUS_CTRL_3, 'B_gt\n3\n'),
            (_PATROCLUS_CTRL_4, '4\n50\n'),
        ],
        [
            'PRINT(undefined_var)\n',
            'VAR X = 1 / 0\n',
            'IF 1 < 2 THEN\nPRINT(1)\n',
        ],
    ),
    'pyrhish85030': (
        'pyRhish',
        'pyRhish line-oriented interpreted language (vars, + - * /, rhish.say, rhish whisper, rhish.listen, rhish check / ha / na) / CPython WASI',
        'https://github.com/Rhishavhere/pyRhish',
        [
            (_PYRHISH_CTRL_1, 'Hi Alice 60\n'),
            (_PYRHISH_CTRL_2, 'adult 3\n'),
            (_PYRHISH_CTRL_3, 'low:18\n'),
            (_PYRHISH_CTRL_4, 'foo_bar 31\n'),
        ],
        [
            'ha : rhish.say("no check")\n',
            'rhish.say(missing_var)\n',
            'unknown command here\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85030a.py', k], tests, ref)
