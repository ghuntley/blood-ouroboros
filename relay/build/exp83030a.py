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


def emit_dromedar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main -> void\n'
        '    IO.print_str("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'drom83030')


def emit_dka(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Dka-Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'dka83030')


wrap = {
    'drom83030': emit_dromedar,
    'dka83030': emit_dka,
}

# --- Dromedar positive controls ---
_DROM_REC = (
    'fn is_even(n:int) -> bool\n'
    '    if n == 0\n'
    '        return true\n'
    '    else\n'
    '        return is_odd(n - 1)\n'
    '\n'
    'fn is_odd(n:int) -> bool\n'
    '    if n == 0\n'
    '        return false\n'
    '    else\n'
    '        return is_even(n - 1)\n'
    '\n'
    'fn main -> void\n'
    '    printf("{0},{1}\\n", is_even(10), is_odd(7))\n'
)

_DROM_LISTS_PARTIAL = (
    'fn add(x:int, y:int) -> int\n'
    '    return x + y\n'
    '\n'
    'fn maybe_msg(flag:bool) -> string?\n'
    '    if flag\n'
    '        return "ok"\n'
    '    return null\n'
    '\n'
    'fn main -> void\n'
    '    let a := [2*x : x in [0...10] : x > 5]\n'
    '    let b := [0|.|4]\n'
    '    let inc3 := add(_, 3)\n'
    '    printf("{0}|{1}|{2}\\n", a, b, inc3(39))\n'
    '    denull m := maybe_msg(true)\n'
    '        IO.print_str(m + "\\n")\n'
    '    else\n'
    '        IO.print_str("none\\n")\n'
    '    denull n := maybe_msg(false)\n'
    '        IO.print_str(n + "\\n")\n'
    '    else\n'
    '        IO.print_str("empty\\n")\n'
)

_DROM_LOOPS = (
    'fn main -> void\n'
    '    mut acc := 0\n'
    '    for i := 0 ..| 5\n'
    '        acc := acc + i\n'
    '    mut j := 1\n'
    '    do\n'
    '        acc := acc + j; j := j + 1\n'
    '    while j <= 3\n'
    '    printf("sum={0}\\n", acc)\n'
)

# --- Dka-Lang-v-1.0 positive controls ---
_DKA_MAP_JOIN = (
    'FUN oopify(a) -> a + "oop"\n'
    'FOR i = 0 TO 2 THEN\n'
    '    PRINT(join(map(["l", "sp"], oopify), ", "))\n'
    'END\n'
)

_DKA_FACT = (
    'FUN fact(n)\n'
    '    IF n <= 1 THEN\n'
    '        RETURN 1\n'
    '    ELSE\n'
    '        RETURN n * fact(n - 1)\n'
    '    END\n'
    'END\n'
    'PRINT(fact(6) + 2 ^ 3)\n'
)

_DKA_WHILE = (
    'VAR i = 0\n'
    'VAR total = 0\n'
    'WHILE i < 10 THEN\n'
    '    VAR i = i + 1\n'
    '    IF i == 3 THEN CONTINUE\n'
    '    IF i > 6 AND NOT (i == 99) THEN BREAK\n'
    '    VAR total = total + i\n'
    'END\n'
    'PRINT(total)\n'
)

SPECS = {
    'drom83030': (
        'dromedar',
        'Statically typed safe language with mutual recursion, lists/comprehensions, partial application, and denull / CPython WASI',
        'https://github.com/ollerwagen/dromedar',
        [
            (_DROM_REC, 'true,true\n'),
            (_DROM_LISTS_PARTIAL, '[12, 14, 16, 18, 20]|[1, 2, 3]|42\nok\nempty\n'),
            (_DROM_LOOPS, 'sum=16\n'),
            (
                emit_dromedar('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'let x := 1\n',
            'fn main -> void\n    let x := 1\n    x := 2\n',
            'fn main -> void\n    let x:int := null\n',
            'fn main -> void\n    let a := 1\n  let b := 2\n',
        ],
    ),
    'dka83030': (
        'Dka-Lang-v-1.0',
        'Imperative/functional scripting language with VAR, IF/ELIF/ELSE, FOR/WHILE, FUN, map/join, and PRINT / CPython WASI',
        'https://github.com/deepakaryaIn/Dka-Lang-v-1.0',
        [
            (_DKA_MAP_JOIN, 'loop, spoop\nloop, spoop\n'),
            (_DKA_FACT, '728\n'),
            (_DKA_WHILE, '18\n'),
            (
                emit_dka('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '   \n',
            'IF 1 == 1 THEN\nPRINT("unclosed")\n',
            'PRINT(10 / 0)\n',
            'PRINT(undefined_identifier)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83030a.py', k], tests, ref)
