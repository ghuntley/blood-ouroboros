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


def _lettir_emit_chunk(s):
    lines = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                lines.append('"' + ''.join(buf) + '" puts')
                buf.clear()
            lines.append(f'{o} cprint')
    if buf:
        lines.append('"' + ''.join(buf) + '" puts')
    return lines


def emit_lettir(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = []
    body.extend(_lettir_emit_chunk(left))
    body.append('"' + D + '" puts')
    body.extend(_lettir_emit_chunk(right))
    prog = 'include std.let\nfnc init\n' + '\n'.join(body) + '\n0 exit\nend\n'
    return _make_source(raw, prog, 'lettir92004')


def emit_pengo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'pengo92004')


wrap = {
    'lettir92004': emit_lettir,
    'pengo92004': emit_pengo,
}


_LETTIR_CTRL_1 = """\
include std.let

macro ten
    10
end

fnc greet
    /* local stack inside function */
    "hi:" puts
    65 cprint
    ten cprint
end

fnc init
    greet
    0 while
        dup 5 >= if
            stop
        ifend
        1 +
        dup print
    whend
    pop
    0 exit
end
"""

_LETTIR_CTRL_2 = """\
include std.let

fnc check
    /* early return test */
    1 1 == if
        "ok\n" puts
        ret
    else
        "bad\n" puts
        1 exit
    elend
end

fnc init
    check
    int n1 := 15
    n1 print
    20 intset n1
    n1 print
    10 20 over print print print
    0 exit
end
"""

_LETTIR_CTRL_3 = """\
include std.let

fnc init
    1 1 == 90 80 < or /* 1 == 1 or 90 < 80 */ if
        100 print
    ifend
    1 1 == 90 80 > and /* 1 == 1 and 90 > 80 */ if
        200 print
    else
        300 print
    elend
    3 2 shl print
    32 3 shr print
    10 20 swap - print
    0 exit
end
"""

_LETTIR_CTRL_4 = """\
include std.let

macro bump
    5 +
end

fnc init
    10 20 2dup + + + print
    7 bump print
    0 exit
end
"""


_PENGO_CTRL_1 = """\
// Functions and closures
func add(left, right)
{
  return left + right;
}
println("3 + 4 = " + add(3, 4));

counter = 0;
while (counter <= 4)
{
  println(counter);
  counter = counter + 1;
}
"""

_PENGO_CTRL_2 = """\
// Returning functions and chained calls
p = println;
p("This prints!");

func math(operation)
{
  func add(left, right)
  {
    return left + right;
  }
  func subtract(left, right)
  {
    return left - right;
  }
  if (operation == "add")
    return add;
  elif (operation == "subtract")
    return subtract;
}

result = math("add")(4, 2);
println("Result is " + result);
result = math("subtract")(4, 2);
println("Result is " + result);
"""

_PENGO_CTRL_3 = """\
// Arithmetic precedence, elif, and print vs println
print("val=");
x = 2 + 3 * 4 - 6 / 2;
println(x);

if (x < 10)
  println("small");
elif (x == 11)
  println("exact");
else
  println("large");
"""

_PENGO_CTRL_4 = """\
// Lexical scoping and recursion
func fib(n)
{
  if (n <= 1)
    return n;
  return fib(n - 1) + fib(n - 2);
}

i = 0;
while (i < 6)
{
  print(fib(i));
  if (i < 5)
    print(",");
  i = i + 1;
}
println("");
"""


SPECS = {
    'lettir92004': (
        'lettir',
        'lettir stack-based compiled language (fnc local frames, inline macros, stack ops, arithmetic/shifts/logic, if/else/ifend/elend, while/stop/whend, int/intset, puts/print/cprint) / CPython WASI',
        'https://github.com/Icarogamer2441/lettir',
        [
            (_LETTIR_CTRL_1, 'hi:A\n1\n2\n3\n4\n5\n'),
            (_LETTIR_CTRL_2, 'ok\n15\n20\n10\n20\n10\n'),
            (_LETTIR_CTRL_3, '100\n200\n12\n4\n10\n'),
            (_LETTIR_CTRL_4, '60\n12\n'),
        ],
        [
            'fnc helper\n  10 print\nend\n',
            '/* top-level comment forbidden */\nfnc init\n  0 exit\nend\n',
            'fnc init\n  1 exit\nend\n',
            'fnc init\n  print\nend\n',
        ],
    ),
    'pengo92004': (
        'Pengo',
        'Pengo C-like interpreted language (first-class/nested func closures, if/elif/else, while, lexical scoping, operator precedence, string concat +, print/println) / CPython WASI',
        'https://github.com/pengiie/Pengo',
        [
            (_PENGO_CTRL_1, '3 + 4 = 7\n0\n1\n2\n3\n4\n'),
            (_PENGO_CTRL_2, 'This prints!\nResult is 6\nResult is 2\n'),
            (_PENGO_CTRL_3, 'val=11\nexact\n'),
            (_PENGO_CTRL_4, '0,1,1,2,3,5\n'),
        ],
        [
            'println(undefined_var);\n',
            'println(10 / 0);\n',
            'func f(a) { return a; }\nf(1, 2);\n',
            'println("missing semicolon")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92004a.py', k], tests, ref)
