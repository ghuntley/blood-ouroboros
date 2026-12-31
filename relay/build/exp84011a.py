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


def _escape_xi_single(s):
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


def emit_free(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = (
            '#[enable(brainfuck)]\n'
            'fn start() {\n'
            '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
            '}\n'
        )
    else:
        left, right = raw.split(D)
        prog = (
            '#[enable(brainfuck)]\n'
            'fn start() {\n'
            '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
            '}\n'
        )
    return _make_source(raw, prog, 'free84011')


def emit_xi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "'" + _escape_xi_single(left) + D + _escape_xi_single(right) + "' print\n"
    return _make_source(raw, prog, 'xi84011')


def emit_customlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('customlang-compiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'display("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'customlang84011')


def emit_hml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'main() = out_string("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'hml84011')


wrap = {
    'free84011': emit_free,
    'xi84011': emit_xi,
    'customlang84011': emit_customlang,
    'hml84011': emit_hml,
}


# --- Positive controls & negative checks ---

_FREE_CTRL_1 = """\
#[enable(brainfuck)]

fn start() {
    println("Hello, world!");
}
"""

_FREE_CTRL_2 = """\
fn start() {
    def a = 5;
    println(add(a, 48));
    inc(&a);
    println(add(a, 48));
    if test() {
        println("True!");
    } else {
        println("False!");
    }
}

fn inc(ptr) {
    *ptr = add(*ptr, 1);
}

fn test() {
    return 1;
}
"""

_FREE_CTRL_3 = """\
/* Dynamic alloc, string write via deref, and manual free loop */
fn start() {
    def str = alloc(16);
    if 1 {
        *str = "FreeOK!\\n\\0";
    } else {
        *str = "Fail!\\n\\0";
    }
    cprint(str);
    free(str, 16);
}

fn cprint(str) {
    def counter = 0;
    def running = *add(str, counter);
    while running {
        print(running);
        counter = add(counter, 1);
        running = *add(str, counter);
    }
}

fn free(ptr, size) {
    while size {
        size = sub(size, 1);
        free_byte(add(ptr, size));
    }
    return 0;
}
"""

_FREE_CTRL_4 = """\
fn start() {
    def n = 4;
    while n {
        println(add(n, 64));
        n = sub(n, 1);
    }
}
"""

_XI_CTRL_1 = """\
// Factorials to 10!
factorial : nat prod
10 ( ++ factorial print ) each-integer
"""

_XI_CTRL_2 = """\
// Fibonacci sequence
(fib) : dup 2 < ( drop swap drop ) ( ( swap over + ) dip -- (fib) ) if
fib : 1 1 rot (fib)
8 ( fib print ) each-integer
"""

_XI_CTRL_3 = """\
// FizzBuzz 1..15
fizzbuzz : dup 15 divisible? (
    'FizzBuzz' print drop
) (
    dup 3 divisible?
    (
        'Fizz' print drop
    ) (
        dup 5 divisible?
        ( 'Buzz' print drop ) ( print ) if
    )
    if
) if

15 ( ++ fizzbuzz ) each-integer
"""

_XI_CTRL_4 = """\
// Stack shuffling, lists, dip, and sum
rot : ( swap ) dip swap
1 2 3 rot . . .
[ 10 20 30 ] sum print
"""

_CUSTOM_CTRL_1 = """\
# Generating Fibonacci Series
let fib1 = 0;
let fib2 = 1;
let fibNext = 0;
let limit = 15;

display("Printing Fibonacci series: ");

while (fib1 < limit) {
    display(fib1);
    fibNext = fib1 + fib2;
    fib1 = fib2;
    fib2 = fibNext;
}
"""

_CUSTOM_CTRL_2 = """\
# Summing up even numbers
let limit = 10;
let sum = 0;
let number = 2;

display("Summing all even numbers up to ");
display(limit);

while (number < limit) {
    sum = sum + number;
    number = number + 2;
}

display("Answer: ");
display(sum);
"""

_CUSTOM_CTRL_3 = """\
# Arithmetic precedence, unary minus, and nested blocks
let a = 2 + 3 * 4 - 8 / 2;
let b = -a + 20;
display(a);
display(b);
let i = 0;
while (i < 2) {
    let inner = i * 5 + 1;
    display(inner);
    i = i + 1;
}
"""

_HML_CTRL_1 = """\
main() = out_string("Hello, World!\\n");
"""

_HML_CTRL_2 = """\
-- Polymorphic lists, recursion, and sequencing
data List(a) of Nil() | Cons(a, List(a));

length(xs : List(a)) : Int =
    case xs {
        Nil() => 0
      | Cons(h, t) => 1 + length(t)
    };

sumList(xs) =
    case xs {
        Nil() => 0
      | Cons(h, t) => h + sumList(t)
    };

main() =
    let nums = Cons(10, Cons(20, Cons(30, Nil()))) in
    let strs = Cons("a", Cons("b", Nil())) in
    out_int(length(nums) + length(strs)) >>
    out_string(":") >>
    out_int(sumList(nums)) >>
    out_string("\\n");
"""

_HML_CTRL_3 = """\
-- Existential closure packing + explicit type annotation
data Closure(a2, b) of Closure(a1, (a1, a2) -> b);

addOffset(env : Int, x : Int) : Int = env + x;

applyClosure(c : Closure(Int, Int), y : Int) : Int =
    case c {
        Closure(env, f) => f(env, y)
    };

seqId(x : a, y : b) : b = y;

main() =
    let c = Closure(100, addOffset) in
    let res = seqId("ignored", applyClosure(c, 23)) in
    out_string("res=") >> out_int(res) >> out_string("\\n");
"""

_HML_CTRL_4 = """\
-- Comparisons and Bool pattern matching from Prelude
absDiff(x, y) =
    case x < y {
        True() => y - x
      | False() => x - y
    };

main() =
    out_int(absDiff(3, 10)) >>
    out_string(",") >>
    out_int(absDiff(15, 4)) >>
    out_string("\\n");
"""


SPECS = {
    'free84011': (
        'free',
        'free Rust-inspired SMPL/Brainfuck pointer esolang (fn start/def/if-else/while var/&/*/alloc/free_byte/add/sub/println) / CPython WASI',
        'https://github.com/adam-mcdaniel/free',
        [
            (_FREE_CTRL_1, 'Hello, world!\n'),
            (_FREE_CTRL_2, '5\n6\nTrue!\n'),
            (_FREE_CTRL_3, 'FreeOK!\n'),
            (_FREE_CTRL_4, 'D\nC\nB\nA\n'),
        ],
        [
            'fn helper() { println("no start"); }\n',
            'fn start() { while 1 { println("bad while"); } }\n',
            '#[enable(brainfuck)]\nfn start() { def x = 256; println(x); }\n',
            'fn start() { if 0 { println("a"); } else if 1 { println("b"); } }\n',
        ],
    ),
    'xi84011': (
        'xi',
        'Xi Factor-inspired dynamic stack-based concatenative language (:/quotations/dip/dup/swap/over/if/each-integer/nat/prod/divisible?/print) / CPython WASI',
        'https://github.com/thesephist/xi',
        [
            (_XI_CTRL_1, '1\n2\n6\n24\n120\n720\n5040\n40320\n362880\n3.6288e+06\n'),
            (_XI_CTRL_2, '1\n1\n2\n3\n5\n8\n13\n21\n'),
            (
                _XI_CTRL_3,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (_XI_CTRL_4, '1\n3\n2\n60\n'),
        ],
        [
            '1 2 unknown_word\n',
            'dup\n',
            "1 'bad' +\n",
        ],
    ),
    'customlang84011': (
        'customlang-compiler',
        'Kompiler statically-checked imperative language (#/let/assignment/while/+ - * / </display) / CPython WASI',
        'https://github.com/ishanawal/customlang-compiler',
        [
            (_CUSTOM_CTRL_1, 'Printing Fibonacci series: \n0\n1\n1\n2\n3\n5\n8\n13\n'),
            (_CUSTOM_CTRL_2, 'Summing all even numbers up to \n10\nAnswer: \n20\n'),
            (_CUSTOM_CTRL_3, '10\n10\n1\n6\n'),
        ],
        [
            'x = 5;\n',
            'let x = 1;\nlet x = 2;\n',
            'let s = "abc" + 1;\n',
        ],
    ),
    'hml84011': (
        'HML',
        'HML strict ML/Haskell-inspired functional language (HM type inference/ADTs/existentials/case/let..in/>>/out_string) / CPython WASI',
        'https://github.com/bmsherman/HML',
        [
            (_HML_CTRL_1, 'Hello, World!\n'),
            (_HML_CTRL_2, '5:60\n'),
            (_HML_CTRL_3, 'res=123\n'),
            (_HML_CTRL_4, '7,11\n'),
        ],
        [
            'helper() = 42;\n',
            'data List(a) of Nil() | Cons(a, List(a));\nmyFunction() = Nil() : List(a);\nmain() = out_int(1);\n',
            'main() = case True() { v => out_int(1) };\n',
            'main() = out_string(123);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84011a.py', k], tests, ref)
