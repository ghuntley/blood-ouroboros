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


def emit_wispproj(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'external printstr: string -> int;\n'
        'const main = printstr("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '");\n'
    )
    return _make_source(raw, prog, 'wispproj85013')


def emit_omarpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OmarPlusPlus wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    out_lines = []
    for ln in lines:
        if D in ln:
            left, right = ln.split(D)
            out_lines.append('dekhao "' + _escape_c_double(left) + D + _escape_c_double(right) + '";')
        else:
            out_lines.append('dekhao "' + _escape_c_double(ln) + '";')
    out_lines.append('shesh')
    prog = '\n'.join(out_lines) + '\n'
    return _make_source(raw, prog, 'omarpp85013')


def emit_cspl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cspl85013')


wrap = {
    'wispproj85013': emit_wispproj,
    'omarpp85013': emit_omarpp,
    'cspl85013': emit_cspl,
}


# --- Positive controls & negative checks ---

_WISP_CTRL_1 = """\
// Recursion, lambdas, currying, let-in, and printf from Wisp spec
external printf: [string, ..] -> int;

const factorial: int -> int = L. int n: (
    if n <= 0 then
        1
    else
        factorial(n - 1) * n
);

const add: int -> int -> int = L. int x: L. int y: x + y;

const main =
    let a = factorial(6) in
    let b = add(10)(32) in
    printf("fact=%d,add=%d\\n", a, b);
"""

_WISP_CTRL_2 = """\
// Enums, structs, tuples, and aliases
external printf: [string, ..] -> int;

typedef enum (
    ENTRY_A = 10,
    ENTRY_B,
    ENTRY_C = 99
) example;

typedef struct (
    int x,
    int y
) vector;

const v: vector = (15, 27);
const sum_vec = L. vector p: (
    alias px = p.x in
    alias py = p.y in
        px + py
);

const main = printf("e=%d,v=%d,hex=%d\\n", example.ENTRY_B, sum_vec(v), \\x2A);
"""

_WISP_CTRL_3 = """\
// Arrays, lists ($ head, ~ tail, -> prepend), slicing, and string concat
external printstr: string -> int;
external printf: [string, ..] -> int;

const arr = [10, 20, 30] ++ [40, 50];
const sub = arr[1 to 4];
const lst = 5 -> { 10, 20, 30 };
const msg = "hi" .. " " .. ('A' as string);

const main = body {
    printstr(msg),
    printf(":len=%d,sub=%d,head=%d,tailhead=%d,ok=%d\\n",
        arr.length, sub[1], $lst, $(~lst), if ?sub then 1 else 0)
};
"""

_WISP_CTRL_4 = """\
// Casting (char/int/any) and typeof runtime checks
external printf: [string, ..] -> int;

const add_any = L. any x, any y: (
    if x typeof int && y typeof int then
        x as int + y as int
    else
        0
);

const nulled = null as array(int);
const ch = (66 as char) as int;

const main = printf("a=%d,b=%d,ch=%d,isnull=%d\\n",
    add_any(7 as any, 8 as any),
    add_any("no" as any, 8 as any),
    ch,
    if !(?nulled) then 1 else 0);
"""

_OMARPP_CTRL_1 = """\
tika Recursive functions, constants, and string concatenation
drubok purno N dhoro 6;

kaj purno fact(purno n) {
    jodi n somoman 0 othoba n somoman 1 {
        ferot 1;
    }
    ferot n gunon fact(n biyog 1);
}

dekhao "fact=" jog fact(N);
shesh
"""

_OMARPP_CTRL_2 = """\
tika Control flow: jodi/onnothayjodi/nahole, ghuro, cholteThako, thamo, chaliyejao
purno sum dhoro 0;
ghuro i dhoro 1 theke 6 {
    jodi i somoman 3 {
        chaliyejao;
    }
    onnothayjodi i somoman 6 {
        thamo;
    }
    nahole {
        sum dhoro sum jog i;
    }
}
purno k dhoro 4;
cholteThako k boro 0 {
    komao k;
    barao sum;
}
dekhao "sum=", sum;
shesh
"""

_OMARPP_CTRL_3 = """\
tika Lists (talika), shared reference, jukto, dorgho, and arithmetic precedence
talika a dhoro [10, 20];
talika b dhoro a;
jukto(b, 30);
purno p dhoro 2 ghat 3 ghat 2;
dosomik r dhoro mulok(144);
dekhao dorgho(a), a[2], p, r, (7 vagfol 2), (7.0 vagfol 2);
shesh
"""

_OMARPP_CTRL_4 = """\
tika Nested scopes, logic operators, and early shesh
purno g dhoro 10;
{
    purno g dhoro 99;
    sottoMitha ok dhoro (noi (5 somoman 6)) ebong (8 boro 3);
    jodi ok {
        dekhao g, ok;
    }
}
dekhao g;
shesh;
dekhao "unreachable";
shesh
"""

_CSPL_CTRL_1 = """\
// Arithmetic, float promotion, modulo, and WriteLn
a = 9
WriteLn("a=", a, ",div=", a / 4, ",fdiv=", 9.0 / 4, ",mod=", a % 5)
"""

_CSPL_CTRL_2 = """\
// While loop and If / Else control flow
a = 9
sum = 0
While a > 4 do {
    If a % 2 == 1 do {
        sum = sum + a
    } Else do {
        sum = sum + 1
    }
    a = a - 1
}
WriteLn("sum=", sum, ",end=", a)
"""

_CSPL_CTRL_3 = """\
// Logical and/or, comparisons, and string concatenation
x = 5
y = 8
If x == 5 and y + 1 == 9 do {
    Write("both:")
}
If x == 4 or y == 8 do {
    fullname = 'Alex' + " " + 'M'
    WriteLn(fullname, ":", x != y, ":", x > y)
}
"""

_CSPL_CTRL_4 = """\
// Nested If/Else and unary minus
v = -12
If v < 0 do {
    If -v == 12 do {
        Write("neg12")
    } Else do {
        Write("other")
    }
}
WriteLn("!")
"""


SPECS = {
    'wispproj85013': (
        'wisp-project',
        'Wisp statically-typed functional language (int/bool/char/string/list/array/tuple/struct/enum/any, L. lambdas, let/alias/typedef/external) / CPython WASI',
        'https://github.com/NoClueBruh/wisp-project',
        [
            (_WISP_CTRL_1, 'fact=720,add=42\n'),
            (_WISP_CTRL_2, 'e=11,v=42,hex=42\n'),
            (_WISP_CTRL_3, 'hi A:len=5,sub=30,head=5,tailhead=10,ok=1\n'),
            (_WISP_CTRL_4, 'a=15,b=0,ch=66,isnull=1\n'),
        ],
        [
            'const bad = L. int n: if n <= 0 then 1 else bad(n - 1);\n',
            'const bad = if true then 1 else "mismatch";\n',
            'external missing: int -> int;\nconst bad = missing(1);\n',
        ],
    ),
    'omarpp85013': (
        'OmarPlusPlus',
        'Omar++ Bangla-keyword imperative language (purno/dosomik/lekha/sottoMitha/talika, dhoro/drubok, jodi/ghuro/cholteThako, kaj/ferot, dekhao, shesh) / CPython WASI',
        'https://github.com/Cyb3rSoldier/OmarPlusPlus',
        [
            (_OMARPP_CTRL_1, 'fact=720\n'),
            (_OMARPP_CTRL_2, 'sum= 16\n'),
            (_OMARPP_CTRL_3, '3 30 512 12.0 3 3.5\n'),
            (_OMARPP_CTRL_4, '99 sotto\n10\n'),
        ],
        [
            'drubok purno MAX dhoro 10;\nMAX dhoro 20;\ndekhao MAX;\nshesh\n',
            'dekhao "before";\npurno x dhoro 3.5;\nshesh\n',
            'dekhao "missing shesh";\n',
        ],
    ),
    'cspl85013': (
        'cs_programming_language',
        'ANTLR4/C#-style imperative language (dynamic int/float/string/bool, If/Else/While do blocks, Write/WriteLn, and/or, // comments) / CPython WASI',
        'https://github.com/AlexMultykh05/cs_programming_language',
        [
            (_CSPL_CTRL_1, 'a=9,div=2,fdiv=2.25,mod=4\n'),
            (_CSPL_CTRL_2, 'sum=23,end=4\n'),
            (_CSPL_CTRL_3, 'both:Alex M:True:False\n'),
            (_CSPL_CTRL_4, 'neg12!\n'),
        ],
        [
            'a = "abc"\nb = "def"\nWriteLn(a > b)\n',
            'if 1 == 1 do {\n    WriteLn("lowercase if invalid")\n}\n',
            'WriteLn(undeclared_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85013a.py', k], tests, ref)
