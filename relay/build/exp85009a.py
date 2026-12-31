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


def _escape_backtick(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '`':
            out.append('\\`')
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


def _escape_josson_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("''")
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


def emit_swiq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Swiq wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'log("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'swiq85009')


def emit_pebble(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pebble-rs wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'pebbl85009')


def emit_sakura(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'main:\n    output << `' + _escape_backtick(left) + D + _escape_backtick(right) + '`\n'
    return _make_source(raw, prog, 'sakura85009')


def emit_angst(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Angst wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'hear me out..\nmumble "' + _escape_c_double(left) + D + _escape_c_double(right) + '" i guess\nthats deep.\n'
    return _make_source(raw, prog, 'angst85009')


def emit_hilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hilang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" -> output\n'
    return _make_source(raw, prog, 'hilang85009')


def emit_josson(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "'" + _escape_josson_sq(left) + D + _escape_josson_sq(right) + "'\n"
    return _make_source(raw, prog, 'josson85009')


wrap = {
    'swiq85009': emit_swiq,
    'pebbl85009': emit_pebble,
    'sakura85009': emit_sakura,
    'angst85009': emit_angst,
    'hilang85009': emit_hilang,
    'josson85009': emit_josson,
}


# --- Swiq controls ---

_SWIQ_CTRL_1 = """\
// Variables, protected try/catch, hex conversion, and string append
set var<Protected> x = 5;
try {
  set x = 2;
} catch (Error as e) {
  log(e);
}
set var msg = "hello";
set msg += ", world!";
log(msg);
set var hx = 0x3F;
log(hx.ConvertToNumber());
"""

_SWIQ_CTRL_2 = """\
// Functions, captures, override, and for loop
set var factor = 3;
func scale(n) [factor] {
  return n * factor;
}
func greeter() {
  return "hi";
}
func override greeter() {
  return "hey";
}
set var sum = 0;
for (set var i = 1; i <= 4; set i++) {
  set sum += scale(i);
}
log(greeter() + ":" + sum.ToString());
"""

_SWIQ_CTRL_3 = """\
// Switcher, reset/archive/restore, and interface defaults
set var k = 2;
switcher(k):
  is 1:
    log("one");
    destroy;
  is 2:
    log("two");
    destroy;

set var v = 10;
set v += 5;
archive v;
restore v;
reset v;
set interface ServerConfig = {
  host: String = "http://localhost",
  port: Number<integerOnly> = 8800
};
set var sc = { port: 5500 }<ServerConfig>;
log(v.ToString() + ":" + sc);
"""

_SWIQ_CTRL_4 = """\
// Arrays, Split, and logical conditions
set var parts = "a,b,c".Split(",");
push(parts, "d");
if (len(parts) == 4 && null == none) {
  log(parts);
}
"""


# --- pebble-rs controls ---

_PEBBLE_CTRL_1 = """\
// Functions, type annotations, and recursion
fn fact(n: int) -> int {
    if n <= 1 {
        return 1;
    }
    return n * fact(n - 1);
}
let res: int = fact(6);
print(res);
"""

_PEBBLE_CTRL_2 = """\
// Block scoping, shadowing, and while loop
let x = 10;
let sum = 0;
{
    let x = 1;
    while x <= 5 {
        sum = sum + x;
        x = x + 1;
    }
}
print(x + sum);
"""

_PEBBLE_CTRL_3 = """\
// Memory ownership primitives: alloc, shared alloc, transfer
let ptr = alloc(42);
let shared_val = shared alloc(8);
let moved = transfer(ptr);
print(moved + shared_val);
"""

_PEBBLE_CTRL_4 = """\
// Built-in argc/argv and string concatenation
let title: String = "Pebble";
print(title + ":" + "ok");
print(argc);
print(argv);
"""


# --- SakuraProgrammingLanguage controls ---

_SAKURA_CTRL_1 = """\
(-: Global constants, multi-var declarations, and boolean logic :-)
const bool j <- true
main:
    bool m, z <- false
    output << `"(m or j) and z = ` << (m or j) and z << ` "\\n`
"""

_SAKURA_CTRL_2 = """\
~~ Arithmetic, multi-L-value assignment, and if-elseif-else-endif
main:
    int x, y
    x, y <- 12
    x <- x + 5
    if (x < y)
        output << `lt` << ^n
    elseif (x = y)
        output << `eq` << ^n
    elseif (x > y)
        output << `gt:` << x - y << ^n
    endif
"""

_SAKURA_CTRL_3 = """\
~~ While loop computing Fibonacci numbers
main:
    int a <- 0
    int b <- 1
    int i <- 0
    int tmp <- 0
    while (i < 7)
        tmp <- a + b
        a <- b
        b <- tmp
        i <- i + 1
    endwhile
    output << `fib7=` << a << ^n
"""

_SAKURA_CTRL_4 = """\
(-: Nested (-: smiley :-) block comments and do-while loop :-)
main:
    int n <- 1
    int prod <- 1
    do
        prod <- prod * n
        n <- n + 1
    while (n <= 5)
    output << `5!=` << prod << ^n
"""


# --- Angst controls ---

_ANGST_CTRL_1 = """\
hear me out..
ugh booleans and all 4 statement terminators
my bool a should be cool;
my bool b should be eh or whatever
anybodies number x should be 6 * 7 i guess
my stringy tag should be "ok" but who cares
as if a is NOT!b and x is 42
    mumble tag + ":" + x;
unless.. b is rad
    mumble "nope" i guess
but whatever
    mumble "other" or whatever
yech
thats deep.
"""

_ANGST_CTRL_2 = """\
hear me out..
ugh do-while loop and array indexing
my buncha nums should be [3, 5, 7, 9];
my number idx should be 0 i guess
my number total should be 0 or whatever
do i hafta
    total should be total + nums[idx] but who cares
    idx should be idx + 1;
even if idx < 4 yech
mumble total i guess
thats deep.
"""

_ANGST_CTRL_3 = """\
hear me out..
ugh maybe / or not. try-catch with throw shade and nada
my stringy state should be nada;
maybe
    throw shade "broken" or whatever
or not.
    state should be "caught" i guess
yech
mumble state but who cares
thats deep.
"""

_ANGST_CTRL_4 = """\
hear me out..
ugh while loop (even if)
my number i should be 1;
my number acc should be 1;
even if i <= 5
    acc should be acc * i;
    i should be i + 1 i guess
yech
mumble acc;
thats deep.
"""


# --- hilang controls ---

_HILANG_CTRL_1 = """\
"15" -> int -> \\x;
"1" -> int -> \\i;
(
    i =< x -> (
        i % ("15" -> int) == ("0" -> int) -> "FizzBuzz"
        | i % ("3" -> int) == ("0" -> int) -> "Fizz"
        | i % ("5" -> int) == ("0" -> int) -> "Buzz"
        | i
    ) -> output;
    i + ("1" -> int) -> i
).loop | pass
"""

_HILANG_CTRL_2 = """\
"10" -> int -> \\n;
"0" -> int -> \\acc;
(
    n > ("0" -> int) -> (
        acc + n -> acc;
        n - ("1" -> int) -> n
    )
).loop | pass;
acc -> str -> output
"""

_HILANG_CTRL_3 = """\
"7" -> int -> \\a;
"6" -> int -> \\b;
a * b == ("42" -> int) && !(a < b) -> "forty-two" -> output | "other" -> output
"""

_HILANG_CTRL_4 = """\
"100" -> int -> \\v;
(
    v > ("200" -> int) -> "high"
    | v > ("50" -> int) -> "mid"
    | "low"
) -> output
"""


# --- josson controls ---

_JOSSON_DOC = """{
  "salesOrderId": "SO0001",
  "customer": {"name": "Peggy", "phone": "+852 62000610"},
  "items": [
    {"itemCode": "B00001", "name": "Shirt", "brand": "WinWin", "qty": 2, "unitPrice": 15.0, "tags": ["SHIRT", "WOMEN"]},
    {"itemCode": "A00308", "name": "Racket", "brand": "OctoPlus", "qty": 1, "unitPrice": 150.0, "unitDiscount": 10.0, "tags": ["TENNIS", "SPORT"]},
    {"itemCode": "A00201", "name": "Shoe", "brand": "WinWin", "qty": 1, "unitPrice": 110.0, "unitDiscount": 10.0, "tags": ["SHOE", "SPORT"]}
  ]
}
---
"""

_JOSSON_CTRL_1 = "'1+2 | 3+4 | 5+6'.split('|')@.split('+').calc(?*2).round(0).join('+').concat('(',?,')/2').@join(' | ')\n"
_JOSSON_CTRL_2 = _JOSSON_DOC + "items[(unitDiscount=null | unitDiscount=0) & !(qty<=1)]*.name\n"
_JOSSON_CTRL_3 = _JOSSON_DOC + "items.sort(itemCode).concat('Item ',##,'/',@.size(),': [',itemCode,'] ',qty,' x ',name).join('\\n')\n"
_JOSSON_CTRL_4 = _JOSSON_DOC + "customer.concat(upperCase(name), ' / ', phone)\n"


SPECS = {
    'swiq85009': (
        'Swiq',
        'Swiq dynamically/gradually-constrained scripting language (set var/<Protected>, func/captures/override, switcher, try/catch, type/interface, hex, log) / CPython WASI',
        'https://github.com/bananakitssu/Swiq',
        [
            (_SWIQ_CTRL_1, "Interpreter error at line 4: cannot assign to protected variable 'x'\nhello, world!\n63\n"),
            (_SWIQ_CTRL_2, 'hey:30\n'),
            (_SWIQ_CTRL_3, 'two\n10:{ host: http://localhost, port: 5500 }\n'),
            (_SWIQ_CTRL_4, '[a, b, c, d]\n'),
        ],
        [
            'set var<Protected> k = 1;\nset k = 2;\n',
            'func<Protected> f() { return 1; }\nfunc override f() { return 2; }\n',
            'set var x = 1;\narchive x;\nlog(x);\n',
        ],
    ),
    'pebbl85009': (
        'pebble-rs',
        'Pebble statically-typed systems language (let, explicit types, fn/return, block scoping/shadowing, alloc/shared alloc/transfer, argc/argv, print) / CPython WASI',
        'https://github.com/mro95/pebble-rs',
        [
            (_PEBBLE_CTRL_1, '720\n'),
            (_PEBBLE_CTRL_2, '25\n'),
            (_PEBBLE_CTRL_3, '50\n'),
            (_PEBBLE_CTRL_4, 'Pebble:ok\n1\n["./output_bin"]\n'),
        ],
        [
            'let x: int = "wrong";\nprint(x);\n',
            'let p = alloc(5);\nlet q = transfer(p);\nprint(p);\n',
            'fn f() -> int { return "bad"; }\nprint(f());\n',
        ],
    ),
    'sakura85009': (
        'SakuraProgrammingLanguage',
        'Sakura SPL-derived imperative language (main:, int/bool/const, <-, backtick strings, if-elseif-else-endif, while/do-while, output << / ^n) / CPython WASI',
        'https://github.com/junie75/SakuraProgrammingLanguage',
        [
            (_SAKURA_CTRL_1, '"(m or j) and z = F "\n'),
            (_SAKURA_CTRL_2, 'gt:5\n'),
            (_SAKURA_CTRL_3, 'fib7=13\n'),
            (_SAKURA_CTRL_4, '5!=120\n'),
        ],
        [
            'main:\n    const int k <- 5\n    k <- 6\n',
            'int x\n    output << x\n',
            'main:\n    int x <- true\n    output << x\n',
        ],
    ),
    'angst85009': (
        'Angst',
        'Angst teen-angst esoteric language (hear me out../thats deep., ugh, my/anybodies, number/stringy/bool/buncha/nada, should be, is, NOT!, mumble) / CPython WASI',
        'https://github.com/woodenikki/Angst',
        [
            (_ANGST_CTRL_1, 'ok:42\n'),
            (_ANGST_CTRL_2, '24\n'),
            (_ANGST_CTRL_3, 'caught\n'),
            (_ANGST_CTRL_4, '120\n'),
        ],
        [
            'my number x should be 1;\nthats deep.\n',
            'hear me out..\nmy number BadName should be 1;\nthats deep.\n',
            'hear me out..\nmumble 42\nthats deep.\n',
        ],
    ),
    'hilang85009': (
        'hilang',
        'hilang pipe-oriented dataflow language (-> int/str, -> \\var, -> var, cond -> expr | fallback, .loop | pass, -> output) / CPython WASI',
        'https://github.com/mushitoriami/hilang',
        [
            (
                _HILANG_CTRL_1,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (_HILANG_CTRL_2, '55\n'),
            (_HILANG_CTRL_3, 'forty-two\n'),
            (_HILANG_CTRL_4, 'mid\n'),
        ],
        [
            '"not_a_number" -> int -> output\n',
            'false -> "unreachable"\n',
            '"1" -> undeclared_var\n',
        ],
    ),
    'josson85009': (
        'josson',
        'Josson JSON query and transformation language (path steps, [expr]/*/@ filters/diversion, */**/~regex, $/?/@/#, aggregate & scalar functions) / CPython WASI',
        'https://github.com/octomix/josson',
        [
            (_JOSSON_CTRL_1, '(2+4)/2 | (6+8)/2 | (10+12)/2'),
            (_JOSSON_CTRL_2, '["Shirt"]'),
            (_JOSSON_CTRL_3, 'Item 1/3: [A00201] 1 x Shoe\nItem 2/3: [A00308] 1 x Racket\nItem 3/3: [B00001] 2 x Shirt'),
            (_JOSSON_CTRL_4, 'PEGGY / +852 62000610'),
        ],
        [
            "items.unknownFunc()\n",
            "'unterminated string\n",
            '{"bad_json": }\n---\ncustomer\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85009a.py', k], tests, ref)
