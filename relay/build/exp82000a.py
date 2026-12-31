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


def emit_chubby(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'class Main {\n'
        '    public void main() {\n'
        '        print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'chubby82000')


def emit_tpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('TPL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() [\n'
        '    print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        ']\n'
    )
    return _make_source(raw, prog, 'tpl82000')


def emit_telid(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'telid82000')


wrap = {
    'chubby82000': emit_chubby,
    'tpl82000': emit_tpl,
    'telid82000': emit_telid,
}


# --- Positive controls & negative checks ---

_CHUBBY_CTRL_1 = """\
# OOP class with private field, constructor, and public method
class Counter {
    private int count;

    public Counter(int start) {
        this.count = start;
    }

    public void add(int delta) {
        this.count = this.count + delta;
    }

    public int value() {
        return this.count;
    }
}

class Main {
    public void main() {
        Counter c = new Counter(10);
        c.add(7);
        c.add(25);
        print("val=" + c.value() + "\\n");
    }
}
"""

_CHUBBY_CTRL_2 = """\
class Main {
    public string classify(int n) {
        if n < 0 then
            return "neg";
        elsif n == 0 then
            return "zero";
        else
            return "pos";
        endif
    }

    public void main() {
        int[] nums = { -3, 0, 5 };
        for i in range(0, nums.length) do
            print(classify(nums[i]) + " ");
        endfor
        int k = 3;
        while k > 0 do
            print(k);
            k = k - 1;
        endwhile
        print("\\n");
    }
}
"""

_CHUBBY_CTRL_3 = """\
class Main {
    public void main() {
        List<int> xs = new List<int>();
        xs.add(11);
        xs.add(22);
        xs.add(33);
        int sum = 0;
        for i in range(xs.size()) do
            sum = sum + xs.get(i);
        endfor
        double ratio = 5.5;
        bool ok = sum == 66 && ratio > 5.0;
        char mark = 'Z';
        print(mark + ":" + ok + ":" + sum + "\\n");
    }
}
"""

_CHUBBY_CTRL_4 = """\
class Main {
    public int fib(int n) {
        if n <= 1 then
            return n;
        endif
        return fib(n - 1) + fib(n - 2);
    }

    public void main() {
        int[] buf = new int[4];
        for i in range(4) do
            buf[i] = fib(i + 5);
        endfor
        print(buf[0] + "," + buf[1] + "," + buf[2] + "," + buf[3] + "\\n");
    }
}
"""

_TPL_CTRL_1 = """\
// Recursive factorial and iterative sum
func factorial_recursion(n)
[
    if n < 2 [
        return 1;
    ] else [
        return n * factorial_recursion(n - 1);
    ]
]

func sum_loop(n)
[
    let s;
    s = 0;
    while n > 0 [
        s = s + n;
        n = n - 1;
    ]
    return s;
]

func main()
[
    let n;
    n = 5;
    print sum_loop(n);
    print factorial_recursion(n);
]
"""

_TPL_CTRL_2 = """\
func gcd(a, b)
[
    while !(b == 0) [
        let q;
        let r;
        q = a / b;
        r = a - q * b;
        a = b;
        b = r;
    ]
    return a;
]

func main()
[
    print "Hello, TPL!";
    print gcd(48, 18);
]
"""

_TPL_CTRL_3 = """\
/* Precedence and nested lexical block scopes */
func eval_logic(x, y)
[
    let ok;
    ok = (x > 3 & y < 10) | (x == 0);
    return ok;
]

func main()
[
    let a;
    a = 2 + 3 * 4;
    [
        let b;
        b = a - 4;
        print b;
    ]
    print eval_logic(a, 7);
    print eval_logic(1, 20);
]
"""

_TPL_CTRL_4 = """\
func fib(n)
[
    if n < 2 [
        return n;
    ]
    return fib(n - 1) + fib(n - 2);
]

func main()
[
    let i;
    i = 6;
    while i < 9 [
        print fib(i);
        i = i + 1;
    ]
]
"""

_TELID_CTRL_1 = """\
// Recursive factorial with prefix notation
let fn factorial n =
  if == n 0
    1
  else
    * n factorial(- n 1);

println(factorial(5));

let y = [10, 20, 30];
for i in .. 1 3 {
  println(+ + i ' - ' [- i 1]y);
}
"""

_TELID_CTRL_2 = """\
/* Mutable counter, const binding, and prefix comparisons */
let const limit = 5;
let counter = 0;
let total = 0;
while < counter limit {
  counter = + counter 1;
  total = + total counter;
}
println(total);
println(* 2 + 3 4);
"""

_TELID_CTRL_3 = """\
let fn add_pair a b = + a b;
let mixed = [1, 'two', true, 4, 'five', false];
let ints = filter(mixed, 'int');
let strs = filter(mixed, 'string');
let joined = concat(ints, strs);
assert(== len(joined) 4);
println(add_pair(parse('19'), 23));
println(type(parse('bad')));
println(joined);
"""

_TELID_CTRL_4 = """\
// Optional semicolon / call binding semantics
let fn mul_wrap x = * x 3;
let a = mul_wrap
(4);
let b = 7;
(* 2 3);
println(a);
println(b);
"""


SPECS = {
    'chubby82000': (
        'chubby-programming-language',
        'Chubby statically-typed OOP language (class/public/private/List<T>/arrays/if-then-elsif-else-endif/for-in-range/while/print) / CPython WASI',
        'https://github.com/karolbystrek/chubby-programming-language',
        [
            (_CHUBBY_CTRL_1, 'val=42\n'),
            (_CHUBBY_CTRL_2, 'neg zero pos 321\n'),
            (_CHUBBY_CTRL_3, 'Z:true:66\n'),
            (_CHUBBY_CTRL_4, '5,8,13,21\n'),
        ],
        [
            'class Secret { private int x = 7; }\nclass Main { public void main() { Secret s = new Secret(); print(s.x); } }\n',
            'class Main { public void main() { int a = 1; int a = 2; print(a); } }\n',
            'class Main { public void main() { int a = "oops"; print(a); } }\n',
        ],
    ),
    'tpl82000': (
        'tiny-programming-language-final',
        'TPL (Iron Oxide) imperative language (func/let/nested [...] blocks/if-else/while/return/print/Pratt exprs) / CPython WASI',
        'https://github.com/alexanderjoe/tiny-programming-language-final',
        [
            (_TPL_CTRL_1, '15\n120\n'),
            (_TPL_CTRL_2, 'Hello, TPL!\n6\n'),
            (_TPL_CTRL_3, '10\ntrue\nfalse\n'),
            (_TPL_CTRL_4, '8\n13\n21\n'),
        ],
        [
            'func main() [\n    x = 5;\n    print x;\n]\n',
            'func id(a) [\n    return a;\n]\nfunc main() [\n    print id(1, 2);\n]\n',
            'func helper() [\n    print 1;\n]\n',
        ],
    ),
    'telid82000': (
        'telid-lang',
        'Telid dynamically-typed prefix-notation language (let const/let fn/prefix ops/.. range/[idx]arr/for-in/while/print/println/filter) / CPython WASI',
        'https://github.com/shreyasm-dev/telid-lang',
        [
            (_TELID_CTRL_1, '120\n1 - 10\n2 - 20\n3 - 30\n'),
            (_TELID_CTRL_2, '15\n14\n'),
            (_TELID_CTRL_3, '42\nvoid\n[1, 4, two, five]\n'),
            (_TELID_CTRL_4, '12\n7\n'),
        ],
        [
            'let const x = 2;\nx = 3;\nprintln(x);\n',
            'assert(== 1 2);\n',
            'println(missing_var);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82000a.py', k], tests, ref)
