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


def _escape_eleet_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '%':
            out.append('\\%')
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


def emit_stone(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Stone wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'stone84023')


def emit_eleet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('EleetScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_eleet_double(left) + D + _escape_eleet_double(right) + '")\n'
    return _make_source(raw, prog, 'eleet84023')


def emit_badge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Badge wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '").\n'
    return _make_source(raw, prog, 'badge84023')


def emit_jcaml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('JCaml wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'spit("' + _escape_c_double(left) + D + _escape_c_double(right) + '");;\n'
    return _make_source(raw, prog, 'jcaml84023')


def emit_fouine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fouine wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print_endline "' + _escape_c_double(left) + D + _escape_c_double(right) + '";;\n'
    return _make_source(raw, prog, 'fouine84023')


def emit_ploi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'ploi84023')


wrap = {
    'stone84023': emit_stone,
    'eleet84023': emit_eleet,
    'badge84023': emit_badge,
    'jcaml84023': emit_jcaml,
    'fouine84023': emit_fouine,
    'ploi84023': emit_ploi,
}


# --- Positive controls & negative checks ---

_STONE_CTRL_1 = """\
// Recursive Fibonacci and while loop
def fib(n) {
    if n < 2 {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
}
odd = 0; even = 0; i = 1
while i < 11 {
    if i % 2 == 0 {
        even = even + i
    } else {
        odd = odd + i
    }
    i = i + 1
}
print fib 10
print even + odd
"""

_STONE_CTRL_2 = """\
class Position {
    x = y = 0
    def move(nx, ny) {
        x = nx; y = ny
    }
}
class Pos3D extends Position {
    z = 0
    def set(nx, ny, nz) {
        x = nx; y = ny; z = nz
    }
}
p = Pos3D.new
p.move(3, 4)
print p.x + p.y
p.set(5, 6, 7)
p.x = 10
print p.x + p.z
"""

_STONE_CTRL_3 = """\
a = [2, 3, 4]
print a[1]
a[1] = "three"
print "a[1]: " + a[1]
b = [["one", 1], ["two", 2]]
print b[1][0] + ": " + b[1][1]
"""

_STONE_CTRL_4 = """\
def make_adder(k) {
    fun (x) { x + k }
}
add5 = make_adder(5)
print add5(17)
"""

_ELEET_CTRL_1 = """\
class Greeter
  property tag
  init do
    @@greeting = "Hello"
  end

  greet do |name|
    greeting = @@greeting
    "%greeting, %name!"
  end
end

class SPGreeter < Greeter
  init do
    @@greeting = "Hola"
  end

  greet do |name|
    "!" + super(name)
  end
end

g = Greeter.new
g.tag = "ok"
println(g.greet('World'))
println(SPGreeter.new.greet('Mundo'))
println(g.tag)
"""

_ELEET_CTRL_2 = """\
SomeConstant = 10
$glob = 5
list = [1, 2, "one" => 1]
list["thing"] = "Something Else"
p = Pair.new("k", 9)
if yes && !off
  i = 0
  sum = 0
  while i < 4
    sum += i
    i += 1
  end
  println(sum + SomeConstant + $glob + list["one"] + p.value)
else
  println("no")
end
println(list["thing"])
"""

_ELEET_CTRL_3 = """\
lambda_add = -> { |a, b| a + b }
println(lambda_add.call(19, 23))
nums = [1, 2, 3, 4]
doubled = nums.map -> { |item| item * 2 }
println(doubled.sum)
println(doubled.inject(0) -> { |acc, x| acc + x })
acc = 0
5.times -> { |i| acc += i }
println(acc)
"""

_ELEET_CTRL_4 = """\
namespace Mathematics
  class Counter
    init do |@val| end
    inc do |d|
      @val += d
      @val
    end
  end
end

c = Mathematics::Counter.new(10)
println(c.inc(5))
rx = r"my name is (?<name>.+)"i
str = "My name is Brandon"
if str =~ rx
  m = str.match(rx)
  n = m["name"]
  println("Hi %n")
end
println("ababab".replace(r"a"g, "c"))
"""

_BADGE_CTRL_1 = """\
@import[prelude].
func factorial(n) if n == 0
                  then 1
                  else n * this(n - 1).
println(factorial(5)).
println(factorial(6)).
"""

_BADGE_CTRL_2 = """\
let x = 12.
println({
    let y = x + 1.
    set x = nothing.
    y
}).
println(x).
println(1 == 0).
println(1 == 1).
"""

_BADGE_CTRL_3 = """\
let println = @builtin[println].
let Point = @struct[x, y].
let p = Point(10, 25).
let add_pair = lambda (a, b) a + b.
println(add_pair(p'x, p'y)).
"""

_BADGE_CTRL_4 = """\
[- block comment
   spanning lines -]
let res = loop {
    break 42.
}.
println(res). % line comment
"""

_JCAML_CTRL_1 = """\
let fibDict = []
let fun fibMem = (a) => int :
    if a == 0 or a == 1
        hump 1
    else if a in fibDict
        hump fibDict[a]
    else
        fibDict[a] = fibMem(a-1) + fibMem(a-2)
        hump fibDict[a]
;;
spit(fibMem(10));;
"""

_JCAML_CTRL_2 = """\
let fun count_occurences = (v, l) => int :
    match l with
    | [] -> 0
    | hd::[] -> hump hd == v ? 1 : 0
    | hd::tl -> hump hd == v ? 1 + count_occurences(v, tl) : count_occurences(v, tl)
;;
let xs = 2 :: [1, 2, 3, 2]
spit(count_occurences(2, xs));;
"""

_JCAML_CTRL_3 = """\
let fun add = (a, b) => int :
    hump a + b;
;;
let fun add2 = add(2);;
let tuplit pair = (2^5, add2(8))
spit(pair);;
spit("\\u{4A}Caml");;
"""

_JCAML_CTRL_4 = """\
let int x = 7
let string label = "ok"
let bool flag = (x > 3) and not false
if flag
    spit(label)
else
    spit("bad")
;;
"""

_FOUINE_CTRL_1 = """\
type 'a tree = Leaf | Node of 'a * 'a tree * 'a tree;;
let rec sum_tree t =
  match t with
  | Leaf -> 0
  | Node (v, l, r) -> v + sum_tree l + sum_tree r;;
let t = Node (10, Node (4, Leaf, Leaf), Node (6, Leaf, Leaf));;
prInt (sum_tree t);;
"""

_FOUINE_CTRL_2 = """\
type exn = E of int;;
let res =
  try
    let x = E 42 in
    raise x
  with E v ->
    print_endline "caught";
    v;;
prInt res;;
"""

_FOUINE_CTRL_3 = """\
let r = ref 10;;
r := !r + 15;;
let arr = aMake 3 1;;
arr.(1) <- !r;;
prInt (arr.(0) + arr.(1) + arr.(2));;
"""

_FOUINE_CTRL_4 = """\
type ok = Machin of (int * int);;
let a = Machin (2, 5);;
let Machin b = a;;
let f = prInt in f 7;;
let xs = 1 :: 2 :: [3] @ [4];;
let inc x = x + 1 in
prInt @@ (5 |> inc |> (fun y -> y + 3));;
prOut b;;
prOut xs;;
"""

_PLOI_CTRL_1 = """\
(define [proc] (lambda [name args body]
    [define (name) (lambda (args) body)]
  )
)

(proc [andor] [x y]
    [if (< (+ x y) 1)
        [0]
        [1]
    ]
)

(proc [fib-nth] [num]
    [if (andor (== num 1) (== num 2))
        [1]
        [+ (fib-nth (- num 1)) (fib-nth (- num 2))]
    ]
)

(print (fib-nth 7) "\\n")
"""

_PLOI_CTRL_2 = """\
(define [xs] (List 10 20 30))
(assert (== (eval (head xs)) 10))
(define [ys] (join (tail xs) [40]))
(print (head ys) " " (eval [+ 2 3 4]) "\\n")
"""

_PLOI_CTRL_3 = """\
(print (^ 2 5) " " (% 17 5) " " (Integer 9.7) " " (Double 4) " " (type [1 2]) "\\n")
"""

_PLOI_CTRL_4 = """\
(define [make-mul] (lambda [k] [lambda [x] [* k x]]))
(put [times3] (make-mul 3))
(print (times3 14) "\\n")
"""


SPECS = {
    'stone84023': (
        'Stone-language',
        'Stone 14-day scripting language (def/fun closures/if-else/while/class-extends-.new/arrays/print) / CPython WASI',
        'https://github.com/wmathor/Stone-language',
        [
            (_STONE_CTRL_1, '55\n55\n'),
            (_STONE_CTRL_2, '7\n17\n'),
            (_STONE_CTRL_3, '3\na[1]: three\ntwo: 2\n'),
            (_STONE_CTRL_4, '22\n'),
        ],
        [
            'print missing_var\n',
            'def f(a, b) { a + b }\nprint f(1)\n',
            'if 1 < 2 {\n  print 1\n',
        ],
    ),
    'eleet84023': (
        'eleetscript',
        'EleetScript Ruby-inspired scripting language (const/$/@@/@/local vars, List/Pair, Regex, do..end, class/</super/property, namespace, -> lambdas, println) / CPython WASI',
        'https://github.com/bbuck/eleetscript',
        [
            (_ELEET_CTRL_1, 'Hello, World!\n!Hola, Mundo!\nok\n'),
            (_ELEET_CTRL_2, '31\nSomething Else\n'),
            (_ELEET_CTRL_3, '42\n20\n20\n10\n'),
            (_ELEET_CTRL_4, '15\nHi Brandon\ncbcbcb\n'),
        ],
        [
            'ConstVal = 1\nConstVal = 2\n',
            'if true\n  println(1)\n',
            'println(1 / 0)\n',
        ],
    ),
    'badge84023': (
        'Badge',
        'Badge functional/imperative language (period-terminated let/set/func, scopes {...}, if/then/elif/else, lambda/this, loop/break, @struct, @builtin[println]) / CPython WASI',
        'https://github.com/pixlark/Badge',
        [
            (_BADGE_CTRL_1, '120\n720\n'),
            (_BADGE_CTRL_2, '13\nnothing\nnothing\n1\n'),
            (_BADGE_CTRL_3, '35\n'),
            (_BADGE_CTRL_4, '42\n'),
        ],
        [
            'set missing = 5.\n',
            'let Point = @struct[x, y].\nlet p = Point(1, 2).\nprintln(p\'z).\n',
            'let x = 1\n',
        ],
    ),
    'jcaml84023': (
        'JCaml',
        'JCaml statically-typed functional/imperative language (let/let fun/=>, if/else if/else, match..with/::, hump/spit, currying, tuplets, lists/dicts, ?:) / CPython WASI',
        'https://github.com/j-woodlee/JCaml',
        [
            (_JCAML_CTRL_1, '89\n'),
            (_JCAML_CTRL_2, '3\n'),
            (_JCAML_CTRL_3, '(32, 10)\nJCaml\n'),
            (_JCAML_CTRL_4, 'ok\n'),
        ],
        [
            'let int x = "wrong"\n',
            'match [1] with | [] -> 0\n',
            'spit(missing_id);;\n',
        ],
    ),
    'fouine84023': (
        'fouine',
        'fouine OCaml-based functional/imperative language (;;, let/let rec/fun, union types, pattern match, try/with/raise, ref, aMake/arr.(i), prInt/prOut/print_endline) / CPython WASI',
        'https://github.com/flupe/fouine',
        [
            (_FOUINE_CTRL_1, '20\n'),
            (_FOUINE_CTRL_2, 'caught\n42\n'),
            (_FOUINE_CTRL_3, '27\n'),
            (_FOUINE_CTRL_4, '7\n9\n(2, 5)\n[1; 2; 3; 4]\n'),
        ],
        [
            'prInt 42\n',
            'type exn = E of int;; raise (E 99);;\n',
            'prInt (1 + true);;\n',
        ],
    ),
    'ploi84023': (
        'ploi-lang',
        'Ploi BYOL-inspired Lisp with [...] Q-expressions and 34 builtins (lambda/define/put/head/tail/eval/join/List/if/assert/throw/print/type) / CPython WASI',
        'https://github.com/ethan-t/ploi-lang',
        [
            (_PLOI_CTRL_1, '13\n'),
            (_PLOI_CTRL_2, '[20] 9\n'),
            (_PLOI_CTRL_3, '32 2 9 4.0 Q-Expression\n'),
            (_PLOI_CTRL_4, '42\n'),
        ],
        [
            '(assert (== 1 2))\n',
            '(throw "boom")\n',
            '(undefined_fn 1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84023a.py', k], tests, ref)
