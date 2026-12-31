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


def emit_langums(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LangUMS print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() { print("' + _escape_c_double(left) + D + _escape_c_double(right) + '"); }\n'
    return _make_source(raw, prog, 'langums87048')


def emit_helter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'helter87048')


def emit_petrichor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PetrichorInterpreter PRINT() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'FUNC MAIN() BEGIN PRINT("' + _escape_c_double(left) + D + _escape_c_double(right) + '") END\n'
    return _make_source(raw, prog, 'petrichor87048')


wrap = {
    'langums87048': emit_langums,
    'helter87048': emit_helter,
    'petrichor87048': emit_petrichor,
}


# --- Positive controls & negative checks ---

_LANGUMS_CTRL_1 = """\
// Globals, arrays, hex literals, while(bar--), and if/else
global foo = 10;
global arr[4];

fn main() {
    var bar = 3;
    while (bar--) {
        foo = foo + 10;
    }
    arr[Player1] = 42;
    arr[Player2] = 0x0f;
    if (arr[Player2] == 15 && foo == 40) {
        print(arr[Player1]);
    } else {
        print(0);
    }
    print(foo);
}
"""

_LANGUMS_CTRL_2 = """\
/* Preprocessor macros, recursion, boolean ops, and multi-line strings */
#define BASE 5

fn fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

fn main() {
    var r = fact(BASE);
    #undef BASE
    if (r == 120 || false) {
        print(\"\"\"line1
line2\"\"\");
    }
    print(r);
}
"""

_LANGUMS_CTRL_3 = """\
// Template functions, unit declarations, and repeat templates
unit MyUnitProps {
    Health = 50,
    Invincible = true
}

fn greet<L>(L, n) {
    if (n > 0) {
        print(L);
    }
}

fn main() {
    spawn(TerranMarine, Player1, 2, "TestLoc", MyUnitProps);
    greet("ZoneA", 1);
    for <PlayerId, Msg> in (Player1, Player2), ("Foo", "Bar") {
        print("Hello, " + Msg, PlayerId);
    }
}
"""

_LANGUMS_CTRL_4 = """\
// Event handlers and poll_events()
global triggered = 0;

bring(Player1, Exactly, 2, TerranMarine, "Gate"),
accumulate(Player1, AtLeast, 25, Gas) => {
    triggered++;
    print("arrived");
}

fn main() {
    spawn(TerranMarine, Player1, 2, "Gate");
    add_resource(Player1, Gas, 30);
    poll_events();
    print(triggered);
}
"""

_HELTER_CTRL_1 = """\
("helter:", (("a", "b"} +, " ok"} +} +
"""

_HELTER_CTRL_2 = """\
(:[>:id]
(:[> (, 1} +:inc]
41 inc id
"""

_HELTER_CTRL_3 = """\
5 (:10:x, :20:y> (, <x:, y:} -} +
"""

_HELTER_CTRL_4 = """\
((("hello" length, 5} =, false !} &, (((10, 3} %, 1} =, (2, 4} <=} &} &
"""

_PETRI_CTRL_1 = """\
FUNC MAIN()
BEGIN
    x = 7
    y = 3
    z = (x + y) * 2 - 4 / 2
    IF z == 18
    BEGIN
        PRINT("z=", z)
    END
    ELSEIF z > 10
    BEGIN
        PRINT("gt10")
    END
    ELSE
    BEGIN
        PRINT("other")
    END
END
"""

_PETRI_CTRL_2 = """\
FUNC MAIN()
BEGIN
    sum = 0
    FOR (i = 1; i <= 5; i = i + 1)
    BEGIN
        inner = i * 2
        sum = sum + inner
    END
    PRINT("sum=", sum)
END
"""

_PETRI_CTRL_3 = """\
FUNC FACT(n)
BEGIN
    IF n <= 1
    BEGIN
        RETURN 1
    END
    RETURN n * CALL FACT(n - 1)
END

FUNC MAIN()
BEGIN
    ans = CALL FACT(6)
    PRINT("fact6=", ans)
END
"""

_PETRI_CTRL_4 = """\
FUNC STEP(a, b)
BEGIN
    IF a < b
    BEGIN
        RETURN b - a
    END
    ELSEIF a == b
    BEGIN
        RETURN 0
    END
    ELSE
    BEGIN
        RETURN a - b
    END
END

FUNC MAIN()
BEGIN
    d1 = CALL STEP(3, 10)
    d2 = CALL STEP(10, 3)
    d3 = CALL STEP(-5, -5)
    PRINT(d1, ":", d2, ":", d3)
END
"""


SPECS = {
    'langums87048': (
        'langums',
        'LangUMS C-like imperative language for StarCraft UMS triggers (fn main(), global/var, arrays, #define/#undef, template fn<T>, repeat for<...>, event =>, """str""", print, // comments) / CPython WASI',
        'https://github.com/LangUMS/langums',
        [
            (_LANGUMS_CTRL_1, '42\n40\n'),
            (_LANGUMS_CTRL_2, 'line1\nline2\n120\n'),
            (_LANGUMS_CTRL_3, 'ZoneA\nHello, Foo\nHello, Bar\n'),
            (_LANGUMS_CTRL_4, 'arrived\n1\n'),
        ],
        [
            'fn helper() { print("no main"); }\n',
            'fn main() { print(undefined_var); }\n',
            'fn main() { var x = 10 / 0; print(x); }\n',
            'fn main() { print("unterminated); }\n',
        ],
    ),
    'helter87048': (
        'helter',
        'Helter esoteric functional data-stream language with mismatched brackets (()[]{}<>), keyed in:expr:out terms, severed-chain closures [...], scope :val:key], and adjuncts <...> / CPython WASI',
        'https://github.com/alephic/helter',
        [
            (_HELTER_CTRL_1, 'helter:ab ok'),
            (_HELTER_CTRL_2, '42\n'),
            (_HELTER_CTRL_3, '-5\n'),
            (_HELTER_CTRL_4, 'true\n'),
        ],
        [
            '(1, 2\n',
            'unknown_ref\n',
            '(10, 0} /\n',
            '"unterminated\n',
        ],
    ),
    'petrichor87048': (
        'PetrichorInterpreter',
        'Petrichor imperative/procedural language with BNF grammar (FUNC MAIN(), CALL, RETURN, BEGIN..END local scopes, IF/ELSEIF/ELSE, FOR(init; cond; change), PRINT(), integer ops) / CPython WASI',
        'https://github.com/vrishinvv/PetrichorInterpreter',
        [
            (_PETRI_CTRL_1, 'z=18\n'),
            (_PETRI_CTRL_2, 'sum=30\n'),
            (_PETRI_CTRL_3, 'fact6=720\n'),
            (_PETRI_CTRL_4, '7:7:0\n'),
        ],
        [
            'FUNC HELPER() BEGIN PRINT("no main") END\n',
            'FUNC MAIN() BEGIN PRINT(missing_var) END\n',
            'FUNC MAIN() BEGIN x = 5 / 0 END\n',
            'FUNC MAIN() BEGIN PRINT("unclosed) END\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87048a.py', k], tests, ref)
