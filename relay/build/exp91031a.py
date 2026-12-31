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


def emit_mono(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('mono wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'component Main {\n'
        '    function start() {\n'
        '        print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mono91031')


def emit_stealth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('stealthlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main: print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'stealth91031')


def emit_receval(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('receval wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '= main function -> void () print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'receval91031')


def emit_rzlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rzlang91031')


wrap = {
    'mono91031': emit_mono,
    'stealth91031': emit_stealth,
    'receval91031': emit_receval,
    'rzlang91031': emit_rzlang,
}


_MONO_CTRL_1 = """\
// Counter & Calculator components
component Counter {
    state {
        count: int = 0,
        name: string = "Counter"
    }

    function increment(): void {
        this.state.count = this.state.count + 1;
    }

    function decrement(): void {
        this.state.count = this.state.count - 1;
    }

    function render(): void {
        print this.state.name + ": " + this.state.count;
    }
}

component Main {
    function start(): void {
        var c: Counter = new Counter();
        for var i = 0; i < 4; i++ {
            c.increment();
        }
        c.decrement();
        c.render();
    }
}
"""

_MONO_CTRL_2 = """\
component Calculator {
    var result = 0;

    function add(value) {
        this.result = this.result + value;
    }

    function subtract(value) {
        this.result = this.result - value;
    }

    function multiply(value) {
        this.result = this.result * value;
    }

    function divide(value) {
        this.result = this.result / value;
    }
}

component Main {
    function start() {
        var calc = new Calculator();
        calc.add(10);
        calc.multiply(2);
        calc.subtract(5);
        calc.divide(3);
        print calc.result;
    }
}
"""

_MONO_CTRL_3 = """\
component Main {
    function fib(n: int): int {
        if (n <= 1) {
            return n;
        }
        return this.fib(n - 1) + this.fib(n - 2);
    }

    function start(): void {
        var nums = [2, 3, 5, 7];
        var total = 0;
        var i = 0;
        while (i < nums.length) {
            total += nums[i];
            i++;
        }
        var meta = {"tag": "sum", "ok": true};
        print meta["tag"] + "=" + total + ",fib=" + this.fib(7);
    }
}
"""

_MONO_CTRL_4 = """\
component TodoItem {
    state {
        text: string = "",
        completed: bool = false
    }

    function setText(t: string): void {
        this.state.text = t;
    }

    function toggle(): void {
        this.state.completed = !this.state.completed;
    }

    function render(): string {
        var cls = this.state.completed ? "done" : "open";
        return "<li class=\\"" + cls + "\\">" + this.state.text + "</li>";
    }
}

component Main {
    function start(): void {
        var item = new TodoItem();
        item.setText("Write Mono");
        item.toggle();
        print item.render();
    }
}
"""

_STEALTH_CTRL_1 = """\
# Enum, branching, and loops
enum Level:
\tLow, Medium, High

addNums(int a, int b):
\treturn a + b

main:
\tint sum = 0
\tfor x in range 5:
\t\tsum += x
\tlvl = Level.High
\tmatch lvl:
\t\tLevel.Low => print "low"
\t\tLevel.High => print "high=" .. sum .. ",add=" .. addNums(3, 4)
\t\t_ => print "other"
"""

_STEALTH_CTRL_2 = """\
// Classes, inheritance, and string methods
class Animal:
\tname = "pet"
\tnew(n):
\t\tthis.name = n
\tspeak:
\t\treturn this.name .. ":sound"

class Dog is a Animal:
\tspeak:
\t\treturn this.name.upper .. ":woof"

main:
\td = new Dog("rex")
\tprint d.speak
\tprint (d instance of Animal) and !(d instance of int)
"""

_STEALTH_CTRL_3 = """\
/* f-strings, ternary, lists, and one-liners */
final tag = "stealth"

doubleIt(x): return x * 2

main:
\tnums = [10, 20, 30]
\tx = 7
\tmsg = f"{tag}:{nums.sum}:{x > 5 ? doubleIt(x) || 0}"
\tprint msg
"""

_STEALTH_CTRL_4 = """\
# C-style for loop, while loop, KV store
main:
\tacc = 1
\tfor i = 1, i <= 4, i++:
\t\tacc *= i
\tsave("fact4", acc)
\ti = 3
\twhile i > 0:
\t\ti--
\tprint "fact=" .. load("fact4") .. ",end=" .. i
"""

_RECEVAL_CTRL_1 = """\
-- Global state, function call, and block expression
= x 10
= add_to_x function -> int (int addend) {
    print(addend)
    = x +(x addend)
}

= main function -> void () {
    = r add_to_x(15)
    print(r)
    print("done")
}
"""

_RECEVAL_CTRL_2 = """\
-! Recursive factorial and conditional expression !-
= fact function -> int (int n)
    if n {
        *(n fact(-(n 1)))
    } else {
        1
    }

= main function -> void () {
    = v fact(5)
    = label if v "nonzero" else "zero"
    print(label)
    print(v)
}
"""

_RECEVAL_CTRL_3 = """\
= countdown_sum function -> int (int n) {
    = acc 0
    while n {
        = acc +(acc n)
        = n -(n 1)
    }
    acc
}

= main function -> void () {
    print(countdown_sum(6))
    print(/(+(100 20) 4))
}
"""

_RECEVAL_CTRL_4 = """\
= area function -> int (int w int h) *(w h)

= main function -> void () {
    = empty {}
    = msg "receval-ok"
    print(msg)
    print(area(7 8))
}
"""

_RZLANG_CTRL_1 = """\
factorial(n) = factorial(n - 1) * n if n > 0 else 1
xs = range(5)
ys = map(factorial, xs)
println(ys)
"""

_RZLANG_CTRL_2 = """\
add_k = k => (x => x + k)
inc5 = add_k(5)
println(inc5(12))
println(binary(10, true))
println(hex(255, true))
"""

_RZLANG_CTRL_3 = """\
idx = 1 if (0x10 == 16 and not false) else 0
funcs = [sin, cos]
val = round(funcs[idx](0))
print("val=")
println(val)
println(length([10, 20, 30, 40]))
"""

_RZLANG_CTRL_4 = """\
nums = sort([9, 2, 7, 1, 5])
println(nums)
println(0b1010 + 0o12 + (15 & 6))
"""


SPECS = {
    'mono91031': (
        'mono',
        'Mono component-based language (component/state/var/function/constructor, new/this, if/else/for/while, arrays/dicts, string escapes, print) / CPython WASI',
        'https://github.com/blackswanalpha/mono',
        [
            (_MONO_CTRL_1, 'Counter: 3\n'),
            (_MONO_CTRL_2, '5\n'),
            (_MONO_CTRL_3, 'sum=17,fib=13\n'),
            (_MONO_CTRL_4, '<li class="done">Write Mono</li>\n'),
        ],
        [
            'component Main { function start() { print missingVar; } }\n',
            'component Helper { function run() { print 1; } }\n',
            'component Main { function start() { print 10 / 0; } }\n',
        ],
    ),
    'stealth91031': (
        'stealthlang',
        'Stealthlang indentation-based scripting language (main:, optional parens, final, enum, class/inheritance, match, for/while/if, f-strings, .. concat, print) / CPython WASI',
        'https://github.com/jake100/stealthlang',
        [
            (_STEALTH_CTRL_1, 'high=10,add=7\n'),
            (_STEALTH_CTRL_2, 'REX:woof\ntrue\n'),
            (_STEALTH_CTRL_3, 'stealth:60:14\n'),
            (_STEALTH_CTRL_4, 'fact=24,end=0\n'),
        ],
        [
            'final x = 1\nmain:\n\tx = 2\n\tprint x\n',
            'print "no main block"\n',
            'main: print 1 / 0\n',
        ],
    ),
    'receval91031': (
        'receval',
        'Receval statically-typed expression language (= assign, function -> ret (params), { ... } blocks, if/else, while, + - * / prefix calls, print) / CPython WASI',
        'https://github.com/milo256/receval',
        [
            (_RECEVAL_CTRL_1, '15\n25\ndone\n'),
            (_RECEVAL_CTRL_2, 'nonzero\n120\n'),
            (_RECEVAL_CTRL_3, '21\n30\n'),
            (_RECEVAL_CTRL_4, 'receval-ok\n56\n'),
        ],
        [
            '= main function -> void () { = x 1 = x "bad" }\n',
            '= f function -> int () 1\n',
            '= main function -> void () print(/(10 0))\n',
        ],
    ),
    'rzlang91031': (
        'rzlang',
        'rzlang calculator & functional scripting language (binary/octal/hex/float literals, lambdas =>, recursive fn(x)=expr, ternary if/else, lists/map/sort, print/println) / CPython WASI',
        'https://github.com/RizalAchp/rzlang',
        [
            (_RZLANG_CTRL_1, '[1, 1, 2, 6, 24]\n'),
            (_RZLANG_CTRL_2, '17\n0b1010\n0xFF\n'),
            (_RZLANG_CTRL_3, 'val=1\n4\n'),
            (_RZLANG_CTRL_4, '[1, 2, 5, 7, 9]\n26\n'),
        ],
        [
            'println(unknown_var)\n',
            'inf_rec(n) = inf_rec(n + 1)\nprintln(inf_rec(0))\n',
            'println(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91031a.py', k], tests, ref)
