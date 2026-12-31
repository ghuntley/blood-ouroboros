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
        elif c == '\a':
            out.append('\\a')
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


def emit_huo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n')
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right[:-1]) + '")\n'
    return _make_source(raw, prog, 'huo84028')


def emit_rice(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'rice84028')


def _acvus_safe_lit(s):
    if '{{' not in s:
        return '"' + _escape_c_double(s) + '"'
    parts = s.split('{{')
    chunks = []
    for idx, p in enumerate(parts):
        if idx > 0:
            chunks.append('"{" + "{"')
        if p:
            chunks.append('"' + _escape_c_double(p) + '"')
    return ' + '.join(chunks)


def emit_acvus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n')
    left, right = raw.split(D)
    right_nl = right[:-1]
    if '{{' not in left and '{{' not in right_nl and not left.endswith('{') and not right_nl.startswith('{'):
        prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right_nl) + '");\n'
    else:
        prog = 'print(' + _acvus_safe_lit(left) + ' + "' + D + '" + ' + _acvus_safe_lit(right_nl) + ');\n'
    return _make_source(raw, prog, 'acvus84028')


def emit_stwic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'stwic84028')


def emit_oceanc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'package main;\n'
        'import "io";\n'
        'func main() int {\n'
        '    io.Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'oceanc84028')


def emit_teeton(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'teeton84028')


wrap = {
    'huo84028': emit_huo,
    'rice84028': emit_rice,
    'acvus84028': emit_acvus,
    'stwic84028': emit_stwic,
    'oceanc84028': emit_oceanc,
    'teeton84028': emit_teeton,
}


# --- Positive controls & negative checks ---

_HUO_CTRL_1 = """\
; Nested array math, reduce, and average
(let y [[1, 2], [3, 4]])
(let z [[3, 4], [5, 6]])
(print (+ y z))
(def avg x (/ (reduce x acc cur (+ acc cur)) (length x)))
(print (avg [1, 2, 3, 4, 13]))
"""

_HUO_CTRL_2 = """\
; Switch, def, do, for, and factorial
(def describe x
    (switch x
        (> 100 "huge")
        (> 50 "medium")
        (< 10 "tiny")
        (default "other")
    )
)
(def factorial n
    (do
        (let z [])
        (for 0 n
            (set (length z) (+ (length z) 1) z)
        )
        (reduce z acc cur (* acc cur) 1)
    )
)
(print (cat (describe 110) ":" (describe "Apple")))
(print (factorial 6))
"""

_HUO_CTRL_3 = """\
; AST passing, map, string ops, and booleans
(def mapper arr fnc
    (do
        (each arr item i
            (set i (run fnc item) arr)
        )
        (return arr)
    )
)
(let words ["hi", "ok"])
(print (mapper words (ast (cat x "!"))))
(print (split "o" "hello world"))
(print (& (! true false) (= "Hey" (cat "He" "y"))))
"""

_HUO_CTRL_4 = """\
; Array map with index and set
(let x [1, 2, 3])
(map x num idx (+ num idx))
(print x)
(print (set 3 "B" "oooooo"))
(print (substring 0 4 "hello world"))
"""

_RICE_CTRL_1 = """\
# Functional map/filter/sort/entries/strings.join pipeline
strings.join("\\n", ...map.new()
    .put(
        "Fruit 1", "Apple",
        "Fruit 2", "Banana",
        "Fruit 3", "Cherry",
        "Fruit 4", "Durian",
        "Fruit 5", "Elderberry"
    )
    .filter(func(entry){
        typeof(entry[1]) == "String" && entry[1].toLower().include("a")
    })
    .entries()
    .sort(func(a,b){a[1]<b[1]})
    .map(func(entry){entry[0]+": "+entry[1]}))
"""

_RICE_CTRL_2 = """\
# First-class block expression and recursive Fibonacci
const fib = func(n) {
    if n < 2 {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
};
const yes = if typeof(true) == "Bool" {
    const res = "fib(10)=";
    res
} else {
    "No"
};
yes + if fib(10) == 55 { "55" } else { "err" }
"""

_RICE_CTRL_3 = """\
# C-style for loop and mutable accumulator
var acc = 0;
for (var i = 0; i < 10; i++) {
    acc = acc + i;
}
if acc == 45 { "sum=45" } else { "bad" }
"""

_RICE_CTRL_4 = """\
# Object literals, list append, and closures
const make_adder = func(base) {
    func(x) { base + x }
};
const add10 = make_adder(10);
const obj = { name: "Vi", "age": 9 };
const xs = list.new().append(obj["name"], ":");
strings.join("", ...xs) + if add10(obj["age"]) == 19 { "19" } else { "0" }
"""

_ACVUS_CTRL_1 = """\
// Exhaustive match, Option/Result, and ? operator
let items = vec([1, 2, 3, 4, 5]);
let count = 0;
let it = as_iter(&items);
while let Some(item) = next(&mut it) {
    if item > 2 {
        count = count + 1;
    };
}
let tag = match count {
    3 => { "three" },
    _ => { "other" },
};
print("count={{count}}:{{tag}}");
"""

_ACVUS_CTRL_2 = """\
// Pipes, lambdas, objects, and borrows
let students = vec([
    { name: "ann", active: true, score: 10 },
    { name: "bob", active: false, score: 99 },
    { name: "cam", active: true, score: 32 },
]);
let names = &students | filter(|x| -> x.active) | map(|x| -> x.name) | join(", ");
let total = &students | filter(|x| -> x.active) | map(|x| -> x.score) | sum();
print("{{names}}={{total}}");
"""

_ACVUS_CTRL_3 = """\
// Collatz walk and numeric casts
let n = 6;
let steps = 0;
while n != 1 {
    n = if n % 2 == 0 { n / 2 } else { 3 * n + 1 };
    steps = steps + 1;
}
let b = 65u64 as u8;
print("steps={{steps}},b={{b}}");
"""

_ACVUS_CTRL_4 = """\
// Deque queue and structural enum match
let q = deque();
push_back(&mut q, 10);
push_back(&mut q, 20);
let first = match pop_front(&mut q) {
    Some(v) => { v },
    None => { -1 },
};
let shape = Shape::Circle(3);
let area = match shape {
    Shape::Circle(r) => { r * r * 3 },
    Shape::Square(s) => { s * s },
};
print("first={{first}},area={{area}}");
"""

_STWIC_CTRL_1 = """\
set greeting = "hello"
set make_greeting = fn(name, g) {
    return (name + " " + g);
}
set pemdas = 3 + 1 * 3;
if (pemdas == 6) {
    return make_greeting("quinn", greeting) + ":ok";
} else {
    return "bad";
}
"""

_STWIC_CTRL_2 = """\
set x = 3 + 8 * 9;
set y = !(x == 75) == false;
set z = 3 + 8 * 9 * 2 + 1 / (8 - 7) * 2;
if (y && z == 149) {
    return "149";
} else {
    return "fail";
}
"""

_STWIC_CTRL_3 = """\
set callthreetimes = fn(x, f) { return f(f(f(x))); }
set double = fn(x) { (x * 2); }
callthreetimes(2, double);
"""

_STWIC_CTRL_4 = """\
set i = 10;
set scale = fn(i) { return (i * 2); }
set a = scale(30);
if (a == 60 && (i + 20) == 30) {
    return "scoped";
} else {
    return "leaked";
}
"""

_OCEANC_CTRL_1 = """\
package main;
import "io";

func change(copy []int) { copy[0] = 99; }
func changeShared(array *[]int) { (*array)[0] = 7; }

func main() int {
    a := []int{1, 2, 3, 4};
    b := a;
    change(a);
    changeShared(&a);
    sl := a[1:3];
    joined := sl + 8;
    io.Println(a[0], b[0], len(joined), joined[2]);
    return 0;
}
"""

_OCEANC_CTRL_2 = """\
package main;
import "io";
import "reflect";

struct Person { name string; age int; }
enum Event { Load, Key(int), Click(x: int, y: int) }

func main() int {
    p := Person{"Ada", 36};
    fields := reflect.Fields(p);
    ev := Event.Key(65);
    io.Println(fields[0].Name, fields[0].Value, reflect.EnumVariant(ev), ev);
    return 0;
}
"""

_OCEANC_CTRL_3 = """\
package main;
import "io";

func fib(n int) int {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}

func main() int {
    buf: buffer<int, 4> = {1, 2, 3, 4};
    buf[3] = fib(9);
    small: i8 = 42;
    wide: int = small;
    io.Println(buf[3], wide);
    return 0;
}
"""

_OCEANC_CTRL_4 = """\
package main;
import "io";

func traceDefer() int {
    defer io.Println("deferred");
    x := 2;
    switch x {
    case 1:
        io.Println("one");
    case 2:
        io.Print("two:");
        fallthrough;
    default:
        io.Println("end");
    }
    return 0;
}

func main() int {
    return traceDefer();
}
"""

_TEETON_CTRL_1 = """\
# Reverse a string into a new list and check equality
word = "teeton"
rev = []
i = len(word) - 1
while (i >= 0) {
    append(rev (get(word i)))
    i = i - 1
}
println(rev)
"""

_TEETON_CTRL_2 = """\
# Bubble sort integers in Teeton
xs = []
append(xs 5)
append(xs 2)
append(xs 8)
append(xs 1)
n = len(xs)
i = 0
while (i < n) {
    j = 0
    while (j < n - 1) {
        a = get(xs j)
        b = get(xs (j + 1))
        if (a > b) {
            set(xs j b)
            set(xs (j + 1) a)
        } else {
            j = j
        }
        j = j + 1
    }
    i = i + 1
}
println(xs)
"""

_TEETON_CTRL_3 = """\
# Reference equality (===) vs structural equality (==) and type rebinding
a = "hi"
b = "hi"
c = a
if ((a == b) && !(a === b) && (a === c)) {
    x = 1
    x = 'Z'
    print(x)
    println(":ok")
} else {
    println("fail")
}
"""

_TEETON_CTRL_4 = """\
# Break inside while loop and char comparisons
i = 0
while (True) {
    if (i > 4) {
        break
    } else {
        i = i + 1
    }
}
if ('a' < 'z') {
    println(i)
} else {
    println(0)
}
"""


SPECS = {
    'huo84028': (
        'huo',
        'Lisp-like interpreted language in C (nested-array math, let/def/do/if/switch/for/each/map/reduce/ast/run/cat/split/print) / CPython WASI',
        'https://github.com/HuoLanguage/huo',
        [
            (_HUO_CTRL_1, '[[4, 6], [8, 10]]\n4.600000\n'),
            (_HUO_CTRL_2, 'huge:other\n720\n'),
            (_HUO_CTRL_3, '["hi!", "ok!"]\n["hell", " w", "rld"]\ntrue\n'),
            (_HUO_CTRL_4, '[1, 3, 5]\noooBoo\nhell\n'),
        ],
        [
            '(+ 1 "bad")\n',
            '(print undefined_var)\n',
            '(unclosed (paren)\n',
            '(/ 10 0)\n',
        ],
    ),
    'rice84028': (
        'rice',
        'Go-embeddable functional scripting language (const/var, func closures, block/if expressions, for/while, list/set/map, spread ..., strings.join, typeof) / CPython WASI',
        'https://github.com/anhcraft/rice',
        [
            (_RICE_CTRL_1, 'Fruit 1: Apple\nFruit 2: Banana\nFruit 4: Durian'),
            (_RICE_CTRL_2, 'fib(10)=55'),
            (_RICE_CTRL_3, 'sum=45'),
            (_RICE_CTRL_4, 'Vi:19'),
        ],
        [
            'const f = func() { missing }; f()\n',
            'const x = 1; x = 2;\n',
            '123 + true\n',
            'if true {\n',
        ],
    ),
    'acvus84028': (
        'acvus',
        'Statically-typed Rust scripting & template language (move/borrow checking, let, if/while let, exhaustive match, Option/Result/?, pipes |, lambdas, as casts) / CPython WASI',
        'https://github.com/ArtBlnd/acvus',
        [
            (_ACVUS_CTRL_1, 'count=3:three\n'),
            (_ACVUS_CTRL_2, 'ann, cam=42\n'),
            (_ACVUS_CTRL_3, 'steps=8,b=65\n'),
            (_ACVUS_CTRL_4, 'first=10,area=27\n'),
        ],
        [
            # Use after move
            'let v = vec([1, 2]); let w = v; print("{{len(v)}}");\n',
            # Non-exhaustive match
            'let x = Some(1); let y = match x { Some(v) => { v } }; print("{{y}}");\n',
            # Division by zero
            'let x = 10 / 0; print("{{x}}");\n',
            # Unclosed block
            'let x = 1; print("{{x}}"',
        ],
    ),
    'stwic84028': (
        'simple-tree-walking-interpreter-c',
        'Tree-walking C custom language (set bindings, fn closures with lexical scope and implicit returns, return, if/else, PEMDAS int/string/bool ops) / CPython WASI',
        'https://github.com/quinnrenaghan/simple-tree-walking-interpreter-c',
        [
            (_STWIC_CTRL_1, 'quinn hello:ok'),
            (_STWIC_CTRL_2, '149'),
            (_STWIC_CTRL_3, '16'),
            (_STWIC_CTRL_4, 'scoped'),
        ],
        [
            'set x = "hi" + 1;\n',
            'set x = unknown_var;\n',
            'if (10) { return 1; }\n',
            '10 / 0;\n',
        ],
    ),
    'oceanc84028': (
        'ocean-c',
        'Ocean statically-typed language (package main, import io/reflect, :=, explicit -> casts, value-semantic []T arrays with bounds checks & slicing, struct/enum, switch, defer) / CPython WASI',
        'https://github.com/ocean-foundation/ocean-c',
        [
            (_OCEANC_CTRL_1, '7 1 3 8\n'),
            (_OCEANC_CTRL_2, 'name Ada Event.Key Event.Key(65)\n'),
            (_OCEANC_CTRL_3, '34 42\n'),
            (_OCEANC_CTRL_4, 'two:end\ndeferred\n'),
        ],
        [
            # Missing package main
            'func main() int { return 0; }\n',
            # Implicit narrowing/sign conversion without -> cast
            'package main; func main() int { x: int = 300; y: u8 = x; return 0; }\n',
            # Out-of-bounds array index
            'package main; func main() int { a := []int{1, 2}; return a[5]; }\n',
            # Unterminated block
            'package main; func main() int {\n',
        ],
    ),
    'teeton84028': (
        'teeton',
        'Teeton dynamically-typed imperative language (Int/Char/Bool/List, strict operator typing & === identity, space-arg append/get/set/len, compulsory if/else, while/break, print/println) / CPython WASI',
        'https://github.com/vknaisl/teeton',
        [
            (_TEETON_CTRL_1, 'noteet\n'),
            (_TEETON_CTRL_2, '[1, 2, 5, 8]\n'),
            (_TEETON_CTRL_3, 'Z:ok\n'),
            (_TEETON_CTRL_4, '5\n'),
        ],
        [
            # Mixing Int and Char with +
            'x = 1 + \'a\'\n',
            # Missing compulsory else branch
            'if (True) { println(1) }\n',
            # Non-Bool condition in if
            'if (1) { println(1) } else { println(0) }\n',
            # Out-of-bounds get
            'xs = []\nget(xs 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84028a.py', k], tests, ref)
