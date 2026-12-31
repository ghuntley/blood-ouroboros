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


def emit_pinerv(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\nexit 0;\n'
    return _make_source(raw, prog, 'pinerv88009')


wrap = {
    'pinerv88009': emit_pinerv,
}


# --- Positive controls & negative checks ---

_PINERV_CTRL_1 = """\
# README countdown loop & basic print/println
println "Hello, Pine!";
counter = 4;

while counter > 0 {
  print "Counting: ";
  println counter;
  counter = counter - 1;
}

println "Done!";
exit 0;
"""

_PINERV_CTRL_2 = """\
# Arithmetic, unary, bitwise, shifts, comparisons, and if/else
x = 10;
y = -3;
z = x * 2 + 5 - (-y);
print "z=";
println z;

bits = 12 ^ 5;
sh = (3 << 4) | (bits & 7);
neg = ~0;
print "sh=";
print sh;
print " neg=";
println neg;

if z > 20 && !(y > 0) {
  println "branchA";
} else {
  println "branchB";
}

if -7 / 2 == -3 && (-8 >> 1) == -4 {
  println "div_shift_ok";
} else {
  println "bad";
}
"""

_PINERV_CTRL_3 = """\
# Fibonacci sequence, GCD, short-circuit logic, and bare println
a = 0;
b = 1;
n = 7;
while n > 0 {
  print a;
  if n > 1 {
    print ",";
  }
  nxt = a + b;
  a = b;
  b = nxt;
  n = n - 1;
}
println;

u = 84;
v = 30;
while u != v {
  if u > v {
    u = u - v;
  } else {
    v = v - u;
  }
}
print "gcd=";
println u;

zero = 0;
if zero != 0 && (10 / zero) == 1 {
  println "fail";
}
if zero == 0 || (10 / zero) == 1 {
  println "short_circuit_ok";
}
"""

_PINERV_CTRL_4 = """\
# String literals, escapes, equality, and early exit
msg = "Tab\\t\\"Q\\"\\\\\\n";
other = "Tab\\t\\"Q\\"\\\\\\n";
print msg;
if msg == other && msg != "nope" {
  println "eq_ok";
} else {
  println "eq_fail";
}
exit;
println "UNREACHABLE";
"""


SPECS = {
    'pinerv88009': (
        'pine-rv',
        'Pine imperative RISC-V-targeting language (32-bit signed ints, strings with escapes, dynamic vars, arithmetic/comparison/logical/bitwise/unary ops, if/else, while, print/println/input, exit, # comments) / CPython WASI',
        'https://github.com/Pineapple-Pineapple/pine-rv',
        [
            (_PINERV_CTRL_1, 'Hello, Pine!\nCounting: 4\nCounting: 3\nCounting: 2\nCounting: 1\nDone!\n'),
            (_PINERV_CTRL_2, 'z=22\nsh=49 neg=-1\nbranchA\ndiv_shift_ok\n'),
            (_PINERV_CTRL_3, '0,1,1,2,3,5,8\ngcd=6\nshort_circuit_ok\n'),
            (_PINERV_CTRL_4, 'Tab\t"Q"\\\neq_ok\n'),
        ],
        [
            'println "unterminated\n',
            'x = 42\nprintln x;\n',
            'println missing_var;\n',
            'x = "abc" + 1;\n',
            'exit 1;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88009a.py', k], tests, ref)
