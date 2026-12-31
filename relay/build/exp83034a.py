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


def emit_admiran(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '%import <io>\n\n'
        'main :: io ()\n'
        'main = putStr "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    )
    return _make_source(raw, prog, 'admiran83034')


def emit_ra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ra-Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ralang83034')


def emit_camllang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('caml-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'display "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'camllang83034')


wrap = {
    'admiran83034': emit_admiran,
    'ralang83034': emit_ra,
    'camllang83034': emit_camllang,
}


# --- Positive controls & negative checks ---

_ADMIRAN_CTRL_1 = """\
|| Sieve of Eratosthenes on infinite lazy list [2 ..]
%import <io>

primes :: [int]
primes = sieve [2 ..]
         where
           sieve (p : xs) = p : sieve [x | x <- xs; x $mod p ~= 0]

main :: io ()
main = primes |> take 12 |> showlist showint |> putStrLn
"""

_ADMIRAN_CTRL_2 = """\
%import <io>

tree ::= Leaf int | Node tree int tree

treeSum :: tree -> int
treeSum (Leaf v) = v
treeSum (Node l v r) = treeSum l + v + treeSum r

classify :: int -> string
classify n
  | n < 0     = "neg"
  | n == 0    = "zero"
  | otherwise = "pos"

main :: io ()
main = let
         t = Node (Leaf 3) 10 (Node (Leaf 2) 5 (Leaf 7))
         labels = map classify [-4, 0, 9]
       in putStrLn (showint (treeSum t) ++ ":" ++ showlist id labels)
"""

_ADMIRAN_CTRL_3 = """\
%import <io>

fib :: int -> int
fib n = case n of
          0 -> 0
          1 -> 1
          k -> fib (k - 1) + fib (k - 2)

main :: io ()
main = [1 .. 7] |> map fib |> foldl (\\a x -> a + x) 0 |> showint |> putStrLn
"""

_ADMIRAN_CTRL_4 = """\
%import <io>

stepList :: [int]
stepList = [10, 15 .. 30]

main :: io ()
main = putStr "ok:" >> putStrLn (showint (sum stepList + 1_000))
"""

_RA_CTRL_1 = """\
// Functions, ranges, slicing, factorial, and interpolation
fn factSum(n: int): int {
    var acc = 0;
    for item in 1..=n {
        acc += item!;
    }
    return acc;
}

var xs = [10, 20, 30, 40, 50, 60];
var sub = xs[0..5:2];
var total = factSum(4);
print($"sub=${sub},last=${xs[-1]},factSum=${total}");
"""

_RA_CTRL_2 = """\
/* Class, ref parameter, switch, and try/catch */
class Counter {
    var value = 0;
    fn Counter(start) {
        this.value = start;
    }
    fn bump(delta = 5) {
        this.value += delta;
    }
}

fn doubleRef(ref x) {
    x *= 2;
}

var c = new Counter(7);
c.bump();
c.bump(3);
var k = c.value;
doubleRef(&k);

var tag = "";
switch (k) {
    case 30:
        tag = "thirty";
        break;
    default:
        tag = "other";
}

try {
    if (20 in [10, 20, 30]) {
        throw "caught";
    }
} catch (err) {
    print($"${err}:${tag}:${k}");
}
"""

_RA_CTRL_3 = """\
// Spread, maps, null-coalescing, strict equality, and do-while
final limit;
limit = 3;
var a = [1, 2];
var b = [0, ...a, 4];
var m = {"x": 11, "y": null};
var y = m["y"] ?? 22;
var i = 0;
var sum = 0;
do {
    sum += b[i];
    i++;
} while (i < limit);
print(sum === 3 && (5 !== "5") ? $"y=${y},sum=${sum}" : "bad");
"""

_RA_CTRL_4 = """\
// Arrow function, C-for loop, hex literals, and ternary
fn mulAdd(a: int, b: int): int => a * b + 1;
var acc = 0;
for (var i = 0; i < 4; i++) {
    acc += mulAdd(i, 2);
}
var hex = 0x10;
print(acc + hex);
"""

_CAML_CTRL_1 = """\
$ Case-insensitive statements, articles, periods, and functions
Define function 'fib' which takes (n) and does:
    If n is less than 2:
        Return n
    Otherwise:
        Return Call function 'fib' with arguments (n - 1) + Call function 'fib' with arguments (n - 2)

Abbreviate function 'fib' to 'f'.
Assign 7 to the target.
display 'fib=' + f(target).
"""

_CAML_CTRL_2 = """\
$$$ Lists, loops, estimates, and getters $$$
Create list nums containing 10, 20, 30
Add 40 to list nums
Remove 20 from list nums
Assign 0 to total
For each item in nums do:
    Increase total by item
Assign 1 to count
Do this until count is greater than 3:
    Increase total by count
    Increase count by 1
display total
display Get second item in list nums
display (55 ~ 60) and ("hello" ~== "hi")
"""

_CAML_CTRL_3 = """\
Set variable word to 'CAMEL'
Create new object called Hero:
    Set Hero's power to 12
    Change Hero's power to 18
display Get case of word + ':' + Get length of word + ':' + Hero's power
display gcd(48, 18) + lcm(4, 6)
"""

_CAML_CTRL_4 = """\
Assign 5 to x
Multiply x by 4
Decrease x by 2
If x == 10:
    display 'ten'
Or if x is greater than 15:
    display 'big:' + Square of 3 + ':' + Squareroot of 81
Otherwise:
    display 'other'
"""


SPECS = {
    'admiran83034': (
        'Admiran',
        'Admiran pure lazy Miranda-based functional language (%import <io>/::/where/list comprehensions/patterns/ADTs/|>/putStrLn) / CPython WASI',
        'https://github.com/taolson/Admiran',
        [
            (_ADMIRAN_CTRL_1, '[2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]\n'),
            (_ADMIRAN_CTRL_2, '27:[neg, zero, pos]\n'),
            (_ADMIRAN_CTRL_3, '33\n'),
            (_ADMIRAN_CTRL_4, 'ok:1100\n'),
        ],
        [
            '%import <io>\nhelper x = x + 1\n',
            '%import <io>\nmain :: io ()\nmain = putStrLn (1 + unknown_name)\n',
            '%import <io>\nmain :: int\nmain = 42\n',
        ],
    ),
    'ralang83034': (
        'Ra-Language',
        'Ra-Language C#-powered interpreted language (var/const/final/fn/class/struct/enum/if/for/while/switch/try/ranges/interpolation/print) / CPython WASI',
        'https://github.com/ZygoteCode/Ra-Language',
        [
            (_RA_CTRL_1, 'sub=[10, 30, 50],last=60,factSum=33\n'),
            (_RA_CTRL_2, 'caught:thirty:30\n'),
            (_RA_CTRL_3, 'y=22,sum=3\n'),
            (_RA_CTRL_4, '32\n'),
        ],
        [
            'const X = 1;\nX = 2;\nprint(X);\n',
            'final f = 10;\nf = 20;\nprint(f);\n',
            'var x = 5;\ndel x;\nprint(x);\n',
        ],
    ),
    'camllang83034': (
        'caml-lang',
        'Caml Language English-like educational language (display/Assign/Set variable/Define function/Call function/If/Repeat/For each/lists/objects) / CPython WASI',
        'https://github.com/ayaan-rulhania/caml-lang',
        [
            (_CAML_CTRL_1, 'fib=13\n'),
            (_CAML_CTRL_2, '86\n30\ntrue\n'),
            (_CAML_CTRL_3, 'upper:5:18\n18\n'),
            (_CAML_CTRL_4, 'big:9:9\n'),
        ],
        [
            "Assign 'secret' to token\nBlock token\ndisplay token\n",
            'Assign 10 to x\nDivide x by 0\ndisplay x\n',
            'display missing_var\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83034a.py', k], tests, ref)
