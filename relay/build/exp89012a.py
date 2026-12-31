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


def emit_gene(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('gene-old wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(println "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'gene89012')


def _hydro_str_parts(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf.clear()
            parts.append(f'{o}.toChar()')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_hydro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hydro wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = _hydro_str_parts(left) + ['"' + D + '"'] + _hydro_str_parts(right)
    prog = 'System.print(' + ' ++ '.join(parts) + ');\n'
    return _make_source(raw, prog, 'hydro89012')


wrap = {
    'gene89012': emit_gene,
    'hydro89012': emit_hydro,
}


_GENE_CTRL_1 = """\
# Hello World and Fibonacci from Gene README
(println "Hello, World!")

(fn add [a b]
  (a + b))

(fn fib [n]
  (if (n < 2)
    n
  else
    ((fib (n - 1)) + (fib (n - 2)))))

(println "(fib 10) =" (fib 10))
(println "sum =" (add 17 25))
"""

_GENE_CTRL_2 = """\
# Classes, constructors, methods, and self /field access
(class Person < Object
  ^final true

  (ctor [name age]
    (/name = name)
    (/age = age))

  (method greet []
    (println "Hello, my name is" /name "age" /age)))

(var alice (new Person "Alice" 30))
(var bob (new Person "Bob" 24))
(alice .greet)
(.greet bob)
"""

_GENE_CTRL_3 = """\
# Homoiconic Gene data nodes, properties, while loops, and boolean logic
(var record (Person ^name "Clara" ^score 92 "tag1" "tag2"))
(println (record .type) (record .name) (record .score))

(var i 1)
(var acc 0)
(while (i <= 5)
  (acc = (acc + (i * i)))
  (i = (i + 1)))
(println "sum_sq =" acc)
(println ((acc == 55) && (! (acc < 50))))
"""

_GENE_CTRL_4 = """\
# Closures, lexical updates, and multi-step arithmetic
(fn make_counter [start step]
  (var n start)
  (fn []
    (n = (n + step))
    n))

(var c (make_counter 10 3))
(println (c) (c) (c))
"""


_HYDRO_CTRL_1 = """\
# Hydro functions, recursion, and string concatenation
fib = func(n) {
    if n < 2 {
        n;
    }
    else {
        fib(n - 1) + fib(n - 2);
    };
};

System.print("fib(9)=" ++ fib(9));
System.print(3 / 2 == 1.5);
System.print("abc".length());
System.print("42".toNumber() + 8);
"""

_HYDRO_CTRL_2 = """\
# Prototypical inheritance and self binding
Object.foo = 5;
bar = Object.create();
System.print(bar.foo == 5);
System.print(1.foo == 5);
System.print(someUndefinedVariable.foo == 5);

Greeter = Object.create();
Greeter.tag = "Hydro";
Greeter.say = func(who) {
    System.print(self.tag ++ ":" ++ who);
};
Greeter.say("world");
"""

_HYDRO_CTRL_3 = """\
# Operator methods, first-class if expressions, special identifiers, and toChar
a=b = 7;
isTall = true;
name = if isTall { "Fred"; } else { "Bob"; };
System.print(name ++ "-" ++ (a=b .+(3)));
System.print(65.toChar() ++ 66.toChar() ++ 67.toChar());
System.print(3.9.floor());
System.print(false.not());
"""

_HYDRO_CTRL_4 = """\
# List static/instance methods and closures
raw = Object.create();
raw.set("0", 10);
raw.set("1", 20);
raw.set("2", 30);
raw.length = 3;

xs = List.from(raw);
xs.add(40);
xs.remove(1);

total = 0;
xs.forEach(func(v, idx) {
    total = total + v + idx;
});
System.print("total=" ++ total ++ " len=" ++ xs.length());
"""


SPECS = {
    'gene89012': (
        'gene-old',
        'Gene homoiconic Lisp-like language ((type ^prop val children...), # comments, fn, if/else, infix ops, class/ctor/method/new, /field, println) / CPython WASI',
        'https://github.com/gene-lang/gene-old',
        [
            (_GENE_CTRL_1, 'Hello, World!\n(fib 10) = 55\nsum = 42\n'),
            (_GENE_CTRL_2, 'Hello, my name is Alice age 30\nHello, my name is Bob age 24\n'),
            (_GENE_CTRL_3, 'Person Clara 92\nsum_sq = 55\ntrue\n'),
            (_GENE_CTRL_4, '13 16 19\n'),
        ],
        [
            '(println missing_symbol)\n',
            '(println (10 / 0))\n',
            '(println "unterminated\n',
        ],
    ),
    'hydro89012': (
        'hydro',
        'Hydro prototype-based expression language (# comments, ;-terminated stmts, doubles, unescaped strings with toChar/++, operator-methods, if/else, func, Object/self, List, System.print) / CPython WASI',
        'https://github.com/ryan3r/hydro',
        [
            (_HYDRO_CTRL_1, 'fib(9)=34\ntrue\n3\n50\n'),
            (_HYDRO_CTRL_2, 'true\ntrue\ntrue\nHydro:world\n'),
            (_HYDRO_CTRL_3, 'Fred-10\nABC\n3\ntrue\n'),
            (_HYDRO_CTRL_4, 'total=83 len=3\n'),
        ],
        [
            'System.print(1)\n',
            '1.missingMethod();\n',
            '"oops".toNumber();\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89012a.py', k], tests, ref)
