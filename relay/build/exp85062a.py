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


def _escape_sml(s):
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
            raise ValueError(f'Unsupported control byte {o:#x} in SML string literal')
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


def emit_perry(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Perry-the-Programming-Langauge wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'yap("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'perry85062')


def emit_sml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'mission TableWrap start\n'
        '    transmit "' + _escape_sml(left) + D + _escape_sml(right) + '";\n'
        'end\n'
    )
    return _make_source(raw, prog, 'sml85062')


def emit_cay(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cay-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'cay85062')


wrap = {
    'perry85062': emit_perry,
    'sml85062': emit_sml,
    'cay85062': emit_cay,
}


# --- Positive controls & negative checks ---

_PERRY_CTRL_1 = """\
// Basic yap, sigma, arithmetic precedence, fr_fr loop, and based check
yap("Hello, World!");
yap(5 + 3 * 2);

sigma x = 3;
yap(x * 2);

fr_fr (x > 0) {
    yap(x);
    sigma x = x - 1;
}

based (x == 0) {
    yap("x is zero");
}
"""

_PERRY_CTRL_2 = """\
// Iterative GCD via Euclidean algorithm using modulo and fr_fr
sigma a = 84;
sigma b = 30;
fr_fr (b != 0) {
    sigma rem = a % b;
    sigma a = b;
    sigma b = rem;
}
yap(a);
based (a == 6 && 1) {
    yap("gcd_ok");
}
"""

_PERRY_CTRL_3 = """\
// Nested loops, conditionals, integer division, and modulo sum
sigma i = 1;
sigma acc = 0;
fr_fr (i <= 5) {
    sigma j = 1;
    fr_fr (j <= i) {
        based ((i + j) % 2 == 0) {
            sigma acc = acc + (i * 10 + j) / 3;
        }
        sigma j = j + 1;
    }
    sigma i = i + 1;
}
yap(acc);
"""

_PERRY_CTRL_4 = """\
// Unary negation, boolean negation, parentheses, and escaped strings
sigma n = -(4 + 2) * 3;
yap(n);
based (!(n > 0) || n == -18) {
    yap("neg:\\"ok\\"");
}
"""

_SML_CTRL_1 = """\
// Functions, check/otherwise, and mission block from README
module int add(int a, int b) start
    return a + b;
end

mission Apollo start
    int fuel = 100;
    check (fuel > 50) start
        transmit "Launch Ready:";
    end
    otherwise start
        transmit "Low Fuel:";
    end
    int result = add(5, 3);
    transmit result;
    transmit "\\n";
end
"""

_SML_CTRL_2 = """\
// Recursive self-call, zero-arg module, and orbit loop
module int zeroArg() start
    return 7;
end

module int fact(int n) start
    check (n <= 1) start
        return 1;
    end
    return n * fact(n - 1);
end

mission OrbitTest start
    int k = zeroArg();
    int sum = 0;
    orbit (k > 0) start
        sum = sum + k;
        k = k - 2;
    end
    transmit "sum=";
    transmit sum;
    transmit ",fact=";
    transmit fact(5);
    transmit "\\n";
end
"""

_SML_CTRL_3 = """\
// Built-ins ignite/percent, implicit int->float promotion, and logic operators
mission Telemetry start
    int raw = 15;
    int boosted = ignite(raw);
    float pct = percent(3.0, 4.0);
    flag ok = (boosted == 40) AND NOT (pct < 70.0) OR false;
    transmit boosted;
    transmit "|";
    transmit pct;
    transmit "|";
    transmit ok;
    transmit "\\n";
end
"""

_SML_CTRL_4 = """\
/* Multi-line comment, nested scope shadowing, and string escapes */
mission Scopes start
    int x = 10;
    start
        int x = 99;
        transmit x;
    end
    transmit ":";
    transmit x;
    transmit "\\t\\"ok\\"\\\\\\n";
end
"""

_CAY_CTRL_1 = """\
// Recursive Fibonacci from Cay README
fn fib(n) {
  if (n < 2) return n;
  return fib(n - 1) + fib(n - 2);
}
print fib(15);
"""

_CAY_CTRL_2 = """\
// While loop, modulo, short-circuit and/or, string concatenation, if/else
let i = 1;
let out = "";
while (i <= 6) {
  if (i % 2 == 0 and i % 3 == 0) {
    out = out + "six";
  } else if (i % 2 == 0 or i == 5) {
    out = out + "hit";
  } else {
    out = out + ".";
  }
  if (i < 6) out = out + ",";
  i = i + 1;
}
print out;
"""

_CAY_CTRL_3 = """\
// Lexical block shadowing and nested closure returning a function
fn makeAdder(base) {
  fn add(delta) {
    return base + delta;
  }
  return add;
}

let x = 100;
{
  let x = 42;
  let plusTen = makeAdder(10);
  print x;
  print plusTen(5);
}
print x;
"""

_CAY_CTRL_4 = """\
// Unary negation, boolean !, nil equality, division/modulo, and escapes
let a = -17;
let b = 5;
print a / b;
print a % b;
print !false and (nil == nil) and (0 != false);
print "line1\\t\\"cay\\"";
"""


SPECS = {
    'perry85062': (
        'Perry-the-Programming-Langauge',
        'Perry C-hosted imperative scripting language (yap, sigma, based, fr_fr, + - * / %, comparisons, // comments) / CPython WASI',
        'https://github.com/trashhpandaaaa/Perry-the-Programming-Langauge',
        [
            (_PERRY_CTRL_1, 'Hello, World!\n11\n6\n3\n2\n1\nx is zero\n'),
            (_PERRY_CTRL_2, '6\ngcd_ok\n'),
            (_PERRY_CTRL_3, '111\n'),
            (_PERRY_CTRL_4, '-18\nneg:"ok"\n'),
        ],
        [
            'yap(missing_var);\n',
            'yap(10 / 0);\n',
            'based (1 == 1) {\n    yap(1);\n',
        ],
    ),
    'sml85062': (
        'space-mission-language',
        'Space Mission Language statically-typed mission-control language (mission/module/start/end, check/otherwise, orbit, transmit, ignite/percent) / CPython WASI',
        'https://github.com/TheWorthless11/space-mission-language',
        [
            (_SML_CTRL_1, 'Launch Ready:8\n'),
            (_SML_CTRL_2, 'sum=16,fact=120\n'),
            (_SML_CTRL_3, '40|75|true\n'),
            (_SML_CTRL_4, '99:10\t"ok"\\\n'),
        ],
        [
            'mission Bad start\n    @fuel = 100;\nend\n',
            'mission Bad start\n    transmit "bad\\q";\nend\n',
            'mission Bad start\n    int x = "wrong";\nend\n',
            'mission Bad start\n    check (10) start\n        transmit 1;\n    end\nend\n',
        ],
    ),
    'cay85062': (
        'cay-lang',
        'Cay C11-style dynamically-typed language (let, fn, if/else, while, return, print, and/or, closures, 64-bit ints, strings, nil) / CPython WASI',
        'https://github.com/KNCn23/cay-lang',
        [
            (_CAY_CTRL_1, '610\n'),
            (_CAY_CTRL_2, '.,hit,.,hit,hit,six\n'),
            (_CAY_CTRL_3, '42\n15\n100\n'),
            (_CAY_CTRL_4, '-3\n-2\ntrue\nline1\t"cay"\n'),
        ],
        [
            'print missing_var;\n',
            'fn add(a, b) { return a + b; }\nprint add(1);\n',
            'print 1 + "two";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85062a.py', k], tests, ref)
