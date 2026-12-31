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
        + "'));\n"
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


def emit_rubi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'output "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'rubi87026')


def emit_dog3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'dog387026')


wrap = {
    'rubi87026': emit_rubi,
    'dog387026': emit_dog3,
}


_RUBI_CTRL_1 = """\
# Basic output, integer arithmetic, and comments
puts "Hello world!!"
puts "number = ", 65536
output "not new line"
output "|"
i = 10
i = i + 43
i = i % 5
i = i - 32
sum = i * (12 / 5)
puts sum
"""

_RUBI_CTRL_2 = """\
for i = 1, i <= 15, i = i + 1
    if i % 15 == 0
        puts "fizzbuzz"
    elsif i % 5 == 0
        puts "buzz"
    elsif i % 3 == 0
        puts "fizz"
    else
        puts i
    end
end
"""

_RUBI_CTRL_3 = """\
def sum(n)
    sm = 0
    for i = 1, i <= n, i = i + 1
        sm = sm + i
    end
    sm
end

def fib(n)
    if n < 2
        n
    else
        fib(n - 1) + fib(n - 2)
    end
end

puts "sum=", sum(10)
puts "fib=", fib(12)
"""

_RUBI_CTRL_4 = """\
def gcd(a, b)
    for k = 0, b != 0, k = k + 1
        t = a % b
        a = b
        b = t
    end
    a
end

puts gcd(1071, 462)
puts -17 / 5, ",", -17 % 5
"""

_DOG3_CTRL_1 = """\
pln Hello world!;
{ pln captured! };
put { pln Inner };
x = 5;
pln "I'm $x$x years old!";
pln "That snake is $x' long!";
pln '20$x5 = 100$';
y = {
    put Foo;
    put Bar
};
pln $y$y
"""

_DOG3_CTRL_2 = """\
put if { eq 1 1 } {
    pln 1 is equal to 1
}
else {
    pln 1 is not equal to 1
};
x = 0;
put while { lt $x 10 } {
    put $x;
    x = { add $x 1 }
};
pln "";
put for item in "ideal,for,csv" split "," {
    pln - $item
}
"""

_DOG3_CTRL_3 = """\
fn add_one (x) {
    put { add $x 1 }
}

fn say_hello () {
    pln Hello world!
}

fn say_hello (name) {
    pln Hello $name
}

fn hug (l,r,%args) {
    put for x in $args {
        put $l$x$r
    }
}

pln { add_one 5 };
say_hello;
say_hello dog3;
hug < > a b c;
pln ""
"""

_DOG3_CTRL_4 = """\
fn find (target, %list) {
    put for x in $list {
        if { eq $x $target } {
            return "found $x"
        };
        put "skipped $x\\n"
    };
    put "not found"
}

pln { find 3 1 2 3 4 };
pln { put a; put b; clear c; put d };
arr = { jarr 1 "two" true };
arr = { jpush $arr 42 };
pln { jlen $arr } { jget $arr 1 } { upper dog3 }
"""


SPECS = {
    'rubi87026': (
        'rubi',
        'Ruby-like integer JIT scripting language (puts/output, # comments, integer arithmetic/comparisons, if/elsif/else/end, C-style for..end, def..end with implicit return and recursion) / CPython WASI',
        'https://github.com/embedded2015/rubi',
        [
            (_RUBI_CTRL_1, 'Hello world!!\nnumber = 65536\nnot new line|-58\n'),
            (_RUBI_CTRL_2, '1\n2\nfizz\n4\nbuzz\nfizz\n7\n8\nfizz\nbuzz\n11\nfizz\n13\n14\nfizzbuzz\n'),
            (_RUBI_CTRL_3, 'sum=55\nfib=144\n'),
            (_RUBI_CTRL_4, '21\n-3,-2\n'),
        ],
        [
            'puts unknown_var\n',
            'if 1 == 1\n    puts "missing end"\n',
            'puts 10 / 0\n',
            'def f(a)\n    a + 1\nend\nputs f(1, 2)\n',
        ],
    ),
    'dog387026': (
        'dog3',
        'String-and-status-code language (// comments, scoped { } output capture, single/double quotes, $var expansion, put/pln/print/println/status/eval, if/else, while, for..in..split, overloaded/variadic fn, return/clear, logic/math/iter/str/json builtins) / CPython WASI',
        'https://github.com/henriquecolini/dog3',
        [
            (_DOG3_CTRL_1, "Hello world!\nInner\nI'm 55 years old!\nThat snake is 5' long!\n20$x5 = 100$\nFooBarFooBar\n"),
            (_DOG3_CTRL_2, '1 is equal to 1\n0123456789\n- ideal\n- for\n- csv\n'),
            (_DOG3_CTRL_3, '6\nHello world!\nHello dog3\n<a><b><c>\n'),
            (_DOG3_CTRL_4, 'found 3\ncd\n4 two DOG3\n'),
        ],
        [
            'pln $undefined_var\n',
            'put { pln unclosed\n',
            'unknown_cmd 1 2 3\n',
            'panic "boom"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87026a.py', k], tests, ref)
