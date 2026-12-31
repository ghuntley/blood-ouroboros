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


def emit_jasl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'start {\n  pr "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n}\n'
    return _make_source(raw, prog, 'jasl89042')


def emit_nerdyyap(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NerdyYap wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'yap "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'nerdyyap89042')


wrap = {
    'jasl89042': emit_jasl,
    'nerdyyap89042': emit_nerdyyap,
}


_JASL_CTRL_1 = """\
;;; Basic types, functions, block calls, and pr/prn
fn:int addTen (a) -> toReturn {
    int 10 + a -> toReturn;
}

fn:nil logPair (x, y) {
    pr "pair=";
    pr x;
    pr ":";
    prn y;
}

block showTypes () {
    int 5 -> a;
    real 1.5 -> b;
    bool true -> c;
    string "ok" -> d;
    byte 65 -> e;
    type a -> ta;
    type b -> tb;
    type e -> te;
    prn ta;
    prn tb;
    prn te;
    call logPair (a, d);
    release c;
}

start {
    call addTen (7) -> res;
    prn res;
    call showTypes ();
}
"""

_JASL_CTRL_2 = """\
;;; Conditionals (if/else and ?/:), while loop, repeat loop, scoping
start {
    int 0 -> i;
    int 0 -> acc;
    while (i < 5) {
        put (acc + i) -> acc;
        put (i + 1) -> i;
    }
    prn acc;

    int 1 -> p;
    repeat 4 times {
        put (p * 2) -> p;
    }
    prn p;

    if (acc > 8) {
        prn "big";
    } else {
        prn "small";
    }

    ? (2 < 1) {
        prn "yes";
    } : {
        prn "no";
    }
}
"""

_JASL_CTRL_3 = """\
;;; Typed arrays (ints, reals, bytes), put/get, for-in
fn:reals makeReals () -> result {
    reals(3) -> result;
    put 2.5 -> result(0);
    put 7.25 -> result(2);
}

start {
    ints(4) -> arr;
    put 11 -> arr(1);
    put 22 -> arr(3);
    get arr(1) -> x;
    get arr(3) -> y;
    prn (x + y);

    call makeReals () -> rs;
    for el in rs {
        prn el;
    }
}
"""

_JASL_CTRL_4 = """\
;;; Lists, ^ and ^^ splice, token operations, append, list_to_string
start {
    list [one two three] -> L;
    string "inserted" -> s;
    list [five six] -> P;
    list [^^L ^s ^^P] -> M;
    list_to_string M -> flat;
    prn flat;

    get_token(3, M) -> tok;
    prn tok;

    set_token(1, [alpha beta gamma], "Z") -> Q;
    add_token("delta", Q);
    index_of("Z", Q) -> idx;
    prn idx;

    append("hi-", "jasl") -> msg;
    prn msg;
}
"""

_NERDYYAP_CTRL_1 = """\
# Variables, arithmetic, comparisons, and if/else
yo x be 10;
yo y be 5 * 2 + 3;
yo name be "NerdyYap";
yo mark be 'N';

if x gets mogged by y {
    yap "X GOT COOKED";
} else {
    yap "X MOGS Y";
}

if y mogs 12 {
    yap name;
}

if (x + 3) larping y {
    yap mark;
    yap y;
}
"""

_NERDYYAP_CTRL_2 = """\
# Loops: while, grind-while, yeet, continue
yo x be 0;
yo sum be 0;
while x gets mogged by 6 {
    yo x be x + 1;
    if x larping 3 {
        continue;
    }
    if x larping 5 {
        yeet;
    }
    yo sum be sum + x;
}
yap sum;

yo g be 2;
grind {
    yap g;
    yo g be g - 1;
} while g mogs 0;
"""

_NERDYYAP_CTRL_3 = """\
# Arrays, indexing, mutation, and for-in loop
yo nums be [10, 20, 30];
yap nums[0];
yo nums[1] be 99;
for item in nums {
    yap item;
}
yo tags be ["alpha", 'B', 42];
yap tags[1];
"""

_NERDYYAP_CTRL_4 = """\
# String concatenation, arithmetic precedence, negative numbers
yo prefix be "v=";
yo val be (10 + 5 * 2) / 4;
yo neg be -7 + 10;
yap prefix + "ok";
yap val;
yap neg;
"""


SPECS = {
    'jasl89042': (
        'jasl',
        'JASL statically-typed block-scoped scripting language (start, int/real/bool/string/byte/list, ints/reals/bytes arrays, put/get/release/type, block/fn:type/call, if/else/?/:, while/repeat/for-in, ^/^^ list splice, pr/prn) / CPython WASI',
        'https://github.com/benhj/jasl',
        [
            (_JASL_CTRL_1, '17\nint\nreal\nbyte\npair=5:ok\n'),
            (_JASL_CTRL_2, '10\n16\nbig\nno\n'),
            (_JASL_CTRL_3, '33\n2.5\n0.0\n7.25\n'),
            (_JASL_CTRL_4, 'one two three inserted five six\ninserted\n1\nhi-jasl\n'),
        ],
        [
            'int 5 -> a;\n',
            'start { int 5 -> a; release a; prn a; }\n',
            'start { ints(2) -> a; get a(5) -> b; }\n',
        ],
    ),
    'nerdyyap89042': (
        'NerdyYap',
        'NerdyYap Gen-Z slang esolang (yo..be vars, arrays/indexing, +-*/ arithmetic, mogs/gets mogged by/larping, if/else, while, grind..while, for..in, yeet/continue, # comments, yap stdout) / CPython WASI',
        'https://github.com/blz542/NerdyYap',
        [
            (_NERDYYAP_CTRL_1, 'X GOT COOKED\nNerdyYap\nN\n13\n'),
            (_NERDYYAP_CTRL_2, '7\n2\n1\n'),
            (_NERDYYAP_CTRL_3, '10\n10\n99\n30\nB\n'),
            (_NERDYYAP_CTRL_4, 'v=ok\n5\n3\n'),
        ],
        [
            "yo c be 'ab';\nyap c;\n",
            'yo a be [[1, 2]];\nyap a;\n',
            'yap missing_var;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89042a.py', k], tests, ref)
