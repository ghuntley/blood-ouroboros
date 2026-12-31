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


def emit_bronze(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '--> ./bronze/io.brz\n'
        'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'bronze88000')


wrap = {
    'bronze88000': emit_bronze,
}


# --- Positive controls & negative checks ---

_BRONZE_CTRL_1 = """\
; Typed variables, arithmetic precedence, string concat, and if block
--> ./bronze/io.brz

# integer = 10
## floating_point = 2.5
$ greeting = "Hello"
% ok = true
# math_val = 1 + 1 / 1 % 2 * 100

? integer == 10 && ok
  write(greeting + " world! ")
.
write("m=%i f=%.1f\\n", math_val, floating_point)
"""

_BRONZE_CTRL_2 = """\
; For loops (2-arg and 3-arg step) and while loop
--> ./bronze/io.brz

@ i 1|4
  write("%i ", i)
.
write("|")

@ j 0|10|3
  write("%i,", j)
.
write("|")

# a = 0
@@ a < 4
  write("%i", a)
  a = a + 1
.
write("\\n")
"""

_BRONZE_CTRL_3 = """\
; Recursive functions, math stdlib, and printf
--> ./bronze/std.brz

^ # add(#a, #b)
  >> a + b
.

^ # fib(#n)
  ? n <= 1
    >> n
  .
  >> fib(n - 1) + fib(n - 2)
.

# sum = add(19, 23)
# f7 = fib(7)
# sq = square(5)
printf("sum=%i fib7=%i sq=%i\\n", sum, f7, sq)
"""

_BRONZE_CTRL_4 = """\
; Classes, visibility modifiers, overloaded constructors, and methods
--> ./bronze/std.brz

^^ Programmer
  _ $ name = "Your average programmer..."
  ___ # secret = 7

  ^ Programmer()
  .

  ^ Programmer($username)
    ? username == "Viper2211"
      username = "Aniruth A"
    .
    name = username
  .

  ^ # printname()
    write(name)
  .

  _ ^ # get_secret()
    >> secret * 6
  .
.

Programmer anon = Programmer()
anon.printname()
write(" -> ")
Programmer me = Programmer("Viper2211")
me.printname()
write(" (%i)\\n", me.get_secret())
"""


SPECS = {
    'bronze88000': (
        'BronzeLang',
        'BronzeLang statically-typed symbol-keyword imperative/OOP language (--> imports, ; comments, #/##/$/% typed vars, ?/@/@@ control flow, ^ functions/>> return, ^^ classes with _/__/___ visibility, write/printf & math stdlib) / CPython WASI',
        'https://github.com/Viper2211/BronzeLang',
        [
            (_BRONZE_CTRL_1, 'Hello world! m=101 f=2.5\n'),
            (_BRONZE_CTRL_2, '1 2 3 |0,3,6,9,|0123\n'),
            (_BRONZE_CTRL_3, 'sum=42 fib7=13 sq=25\n'),
            (_BRONZE_CTRL_4, 'Your average programmer... -> Aniruth A (42)\n'),
        ],
        [
            '--> ./bronze/io.brz\nwrite("unterminated\n',
            'write("missing io import")\n',
            '--> ./bronze/io.brz\n# x = "wrong type"\n',
            '--> ./bronze/io.brz\n? 1 == 1\n  write("missing dot")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88000a.py', k], tests, ref)
