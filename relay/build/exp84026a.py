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


def _escape_c_double(s, escape_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif escape_dollar and c == '$':
            out.append('\\$')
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


def _escape_lbd_str(s):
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
        elif c == '\x00':
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\u{%x}' % o)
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


def emit_funxy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Funxy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left, escape_dollar=True) + D + _escape_c_double(right, escape_dollar=True) + '")\n'
    return _make_source(raw, prog, 'funxy84026')


def emit_lbd(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_lbd_str(left) + D + _escape_lbd_str(right) + '")\n'
    return _make_source(raw, prog, 'lbd84026')


def emit_cpm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('C+- wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cpm84026')


wrap = {
    'funxy84026': emit_funxy,
    'lbd84026': emit_lbd,
    'cpm84026': emit_cpm,
}


# --- Positive controls & negative checks ---

_FUNXY_CTRL_1 = """\
import "lib/list" (filter)

fun qsort(xs) {
    match xs {
        [] -> []
        [pivot, ...rest] -> {
            less = filter(\\x -> x < pivot, rest)
            greater = filter(\\x -> x >= pivot, rest)
            qsort(less) ++ [pivot] ++ qsort(greater)
        }
    }
}

print $ qsort([3, 1, 4, 1, 5, 9, 2, 6])
"""

_FUNXY_CTRL_2 = """\
type Shape = Circle Float | Rectangle Float Float

fun area(s: Shape) -> Float {
    match s {
        Circle r -> 3.14 * r * r
        Rectangle w h -> w * h
    }
}

x: Int | String = 42
name: String? = "Alice"
print("x=${x} name=${name} a1=${area(Circle(2.0))} a2=${area(Rectangle(3.0, 4.0))}")
"""

_FUNXY_CTRL_3 = """\
users = [
    { name: "admin", role: "root", active: true },
    { name: "bob", role: "guest", active: false },
    { name: "carol", role: "dev", active: true }
]

results = []
for u in users {
    if u.active {
        results = results ++ [u.name]
    }
}

piped = users |> filter(\\u -> u.active) |> map(\\u -> stringToUpper(u.name))
print(results)
print(piped)
"""

_FUNXY_CTRL_4 = """\
fun route(method, path) {
    match (method, path) {
        ("GET", "/users/{id}") -> "user:" ++ id
        ("GET", "/files/{...rest}") -> "file:" ++ rest
        _ -> "404"
    }
}

print(route("GET", "/users/42"))
print(route("GET", "/files/a/b/c.txt"))
"""

_LBD_CTRL_1 = """\
-- Hindley-Milner recursive Fibonacci, compose, and ADT pattern matching
fibonacci : Int -> Int = \\n.
    (if (lt n 2) n (add (fibonacci (sub n 1)) (fibonacci (sub n 2))))

compose = \\f. \\g. \\x. (f (g x))

type Shape = Circle Float | Rect Float Float

area : Shape -> Float = \\s. match s
    | Circle r -> (mul 3.14 (mul r r))
    | Rect w h -> (mul w h)

(println (show (map fibonacci (range 0 10))))
(println ((compose show (mul 2)) 21))
(println (show (map area [(Circle 1.0), (Rect 2.0 3.0)])))
"""

_LBD_CTRL_2 = """\
type Tree<a> =
    | Leaf
    | Node Tree<a> a Tree<a>

depth : Tree<a> -> Int = \\t. match t
    | Leaf -> 0
    | Node left _ right -> (add 1 (max (depth left) (depth right)))

orZero : Option<Int> -> Int = \\o. match o
    | Some x -> x
    | None -> 0

(println (show (depth (Node Leaf 1 (Node Leaf 2 Leaf)))))
(println (show (map Some [1, 2])))
(println (show (orZero None)))
"""

_LBD_CTRL_3 = """\
-- Lazy evaluation, tuples, Result, and IO bind
report : String -> String = \\line. match (parseInt line)
    | Ok n -> (concat "number " (show n))
    | Err e -> (concat "bad input: " e)

p : (Int, String) = (1, "one")
swap : (a, b) -> (b, a) = \\(x, y). (y, x)

(println (report "4x2"))
(println (report "77"))
(println (show (match (Some (error "unused")) | Some _ -> 1 | None -> 0)))
(println (show (p, (swap p))))
"""

_LBD_CTRL_4 = """\
-- Type classes and IO sequencing
member : Eq<a> => a -> List<a> -> Bool =
    \\x. \\xs. (foldr \\y. \\found. (or (eq x y) found) False xs)

largest = \\xs. (mapOption \\first. (foldl max first xs) (head xs))

shout : String -> IO<Unit> = \\msg.
    let loud = (concat msg "!") in
    (println loud)

(sequence [(println (show (member 3 [1, 2, 3]))), (println (show (largest [3, 9, 5]))), (shout "done")])
"""

_CPM_CTRL_1 = """\
// Mixed dynamic types, constants, and string/numeric coercion
var str = "Hello";
str = str + "1";
print(str);

str = 21 + 2 + 18;
print(str);

val worldString = "World";
val answerNumber = 42;
print(worldString + answerNumber);
print(worldString - answerNumber);
"""

_CPM_CTRL_2 = """\
/* Float promotion and numeric string parsing */
val pi = 3.14;
val ans = 42;
print(pi + ans);

val numStr = "134";
print(numStr - ans);
print(numStr + ans);
"""

_CPM_CTRL_3 = """\
var a = "5.5";
var b = "123.4";
var answer = a + a + b + b;
print("Concat: " + answer);
val a_num = a - 0;
val b_num = b - 0;
answer = a_num + a_num + b_num + b_num;
print("Perimeter: " + answer);
"""

_CPM_CTRL_4 = """\
var x;
x = 100 - 25 + 10;
val tag = "Result=";
print(tag + (x - 5));
"""


SPECS = {
    'funxy84026': (
        'funxy',
        'Funxy statically-typed multi-paradigm scripting language (fun/lambdas/type ADTs/unions/match/pipes/records/lists/${expr}/print) / CPython WASI',
        'https://github.com/funvibe/funxy',
        [
            (_FUNXY_CTRL_1, '[1, 1, 2, 3, 4, 5, 6, 9]\n'),
            (_FUNXY_CTRL_2, 'x=42 name=Alice a1=12.56 a2=12.0\n'),
            (_FUNXY_CTRL_3, '["admin", "carol"]\n["ADMIN", "CAROL"]\n'),
            (_FUNXY_CTRL_4, 'user:42\nfile:a/b/c.txt\n'),
        ],
        [
            'x: Int = "oops"\nprint(x)\n',
            'fun f(a: Int) -> Int { a }\nprint(f("bad"))\n',
            'print(undefined_var)\n',
        ],
    ),
    'lbd84026': (
        'lambda-discipline',
        'Lambda Discipline lazy Hindley-Milner functional language (\\x. body/let/type ADTs/exhaustive match/tuples/lists/type classes/IO) / CPython WASI',
        'https://github.com/lambda-discipline/lambda-discipline',
        [
            (_LBD_CTRL_1, '[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]\n42\n[3.14, 6.0]\n'),
            (_LBD_CTRL_2, '2\n[(Some 1), (Some 2)]\n0\n'),
            (_LBD_CTRL_3, 'bad input: cannot parse "4x2" as an `Int`\nnumber 77\n1\n((1, "one"), ("one", 1))\n'),
            (_LBD_CTRL_4, 'True\n(Some 9)\ndone!\n'),
        ],
        [
            '(println (show (add 1 1.5)))\n',
            '(add 1 2)\n',
            '(println (show (eq (\\x. x) (\\y. y))))\n',
        ],
    ),
    'cpm84026': (
        'cpm_compiler',
        'C+- dynamically-typed imperative language (var/val, compile-time redeclaration/const checks, Int/Float/String +/- coercion, print) / CPython WASI',
        'https://github.com/IVladimirA/cpm_compiler',
        [
            (_CPM_CTRL_1, 'Hello1\n41\nWorld42\n-42\n'),
            (_CPM_CTRL_2, '45.14\n92\n13442\n'),
            (_CPM_CTRL_3, 'Concat: 5.55.5123.4123.4\nPerimeter: 257.8\n'),
            (_CPM_CTRL_4, 'Result=80\n'),
        ],
        [
            'val c = 10;\nc = 20;\nprint(c);\n',
            'var x = 1;\nvar x = 2;\nprint(x);\n',
            'print(missing_ident);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84026a.py', k], tests, ref)
