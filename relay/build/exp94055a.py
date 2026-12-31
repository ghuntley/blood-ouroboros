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


def _escape_minese(s):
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


def emit_minese(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'define main(var args) {\n    print("' + _escape_minese(left) + D + _escape_minese(right) + '");\n}\n'
    return _make_source(raw, prog, 'minese94055')


wrap = {
    'minese94055': emit_minese,
}


_MINESE_CTRL_1 = r"""// Classes, instance fields/methods, reference equality, and null
var global = 5;

class Person {
    var name;
    var surname = "Smith";

    define description() {
        return name + " " + surname;
    }
}

define main(var args) {
    var ethan = Person();
    var alias = ethan;
    var other = Person();
    ethan.name = "Ethan";
    ethan.surname = "Mines";
    other.name = "Ada";

    var jerry = null;
    if (jerry == null) println("null-ok");
    if (ethan == alias && ethan != other) println("ref-eq");
    println(ethan.description(), "|", other.description(), "|g=", global);
}
"""

_MINESE_CTRL_2 = r"""// Dynamic arrays, while loop, if/else-if/else, modulo, and brace-optional single statements
define hi() println("Hi");

define main(var args) {
    hi();
    var x = [5, 3, 4, "Minese", 9];
    append(x, "tail");
    set(x, 1, 42);

    var i = 0;
    while (i < len(x)) {
        if (i > 0) print(",");
        print(get(x, i));
        i = i + 1;
    }
    println("");

    var checks = [15, 9, 10, 7];
    var k = 0;
    while (k < len(checks)) {
        var num = get(checks, k);
        if ((num % 15) == 0) print("Fizzbuzz");
        else if ((num % 3) == 0) print("Fizz");
        else if ((num % 5) == 0) print("Buzz");
        else print("...");
        if (k + 1 < len(checks)) print("|");
        k = k + 1;
    }
    println("");
}
"""

_MINESE_CTRL_3 = r"""// Higher-order lambda closures, local define functions, and recursion
define fib(var n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

define make_scaler(var factor) {
    return lambda(var v) return v * factor; ;
}

define main(var args) {
    var summation = lambda(var accumulator, var operand) return accumulator + operand; ;

    define reduce(var values, var reduction) {
        var accumulator = 0;
        var i = 0;
        while (i < len(values)) {
            accumulator = reduction(accumulator, get(values, i));
            i = i + 1;
        }
        return accumulator;
    }

    var nums = [68, 42, 21, 11];
    var triple = make_scaler(3);
    println("sum=", reduce(nums, summation), "|triple=", triple(7), "|fib=", fib(8));
}
"""

_MINESE_CTRL_4 = r"""/* Multi-line comments, atoi, escapes, and print vs println */
define main(var args) {
    var a = atoi("12");
    var b = atoi("30");
    print("calc:", a + b);
    print("\t\"esc\"\\\n");
    println("done");
}
"""


SPECS = {
    'minese94055': (
        'Minese',
        'Minese dynamically-typed OOP/FP interpreted language (var, class/methods, define, lambda closures, if/else, while, arrays len/get/set/append, atoi, null, main(var args), print/println) / CPython WASI',
        'https://github.com/elmines/Minese',
        [
            (_MINESE_CTRL_1, 'null-ok\nref-eq\nEthan Mines|Ada Smith|g=5\n'),
            (_MINESE_CTRL_2, 'Hi\n5,42,4,Minese,9,tail\nFizzbuzz|Fizz|Buzz|...\n'),
            (_MINESE_CTRL_3, 'sum=142|triple=21|fib=21\n'),
            (_MINESE_CTRL_4, 'calc:42\t"esc"\\\ndone\n'),
        ],
        [
            'define helper() { println("no main"); }\n',
            'define main(var args) { println(missing_var); }\n',
            'define main(var args) { println(10 / 0); }\n',
            'define main(var args) { var a = [1, 2]; println(get(a, 5)); }\n',
            'class Box { var v = 1; }\ndefine main(var args) { var b = Box(9); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {k: {'name': name, 'desc': desc, 'ref': ref} for k, (name, desc, ref, _, _) in SPECS.items()}
tools = ['lang_minese.py', 'exp94055a.py']


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp94055a.py', k], tests, ref)
