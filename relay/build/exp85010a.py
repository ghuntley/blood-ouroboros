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


def emit_turtlepost(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'turtlepost85010')


def emit_nool(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NOOL echo() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'echo("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'nool85010')


def emit_xarpite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xarpite expression wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'xarpite85010')


wrap = {
    'turtlepost85010': emit_turtlepost,
    'nool85010': emit_nool,
    'xarpite85010': emit_xarpite,
}


# --- Positive controls ---

_TP_CTRL_1 = """\
/Arithmetic, subroutine call, and label jump from TurtlePost README/
4 @powerof2 call
println
2 3 add println
@end jump

@powerof2:
    dup mul
    ret
"""

_TP_CTRL_2 = """\
/Globals, conditional jumpif loop computing factorial of 5 = 120/
1 &acc write
1 &i write

@loop:
    &i read 5 gt @done jumpif
    &acc read &i read mul &acc write
    &i read 1 add &i write
    @loop jump

@done:
    &acc read println
"""

_TP_CTRL_3 = """\
/Lists, push pop get set del, string concat and typeof/
{ "a" "b" "c" } &lst write
&lst read "d" push
&lst read "B" 1 set
&lst read 0 get
&lst read pop concat
&lst read 1 get concat
"|" concat
&lst read typeof concat
println
"""

_TP_CTRL_4 = """\
/Boolean logic, stack ops swap over, and comparisons/
5 3 gt
10 10 eq
and
not
false xor
string
"|" concat
2 9 swap over sub swap drop string concat
println
"""

_NOOL_CTRL_1 = """\
// Fibonacci with skill, stat, quest, array push and negative indexing
skill fibonacci(n) {
  stat fib = [0, 1];
  stat i = 2;
  stat newValue = 0;
  quest (i <= n) {
    newValue = fib[i - 1] + fib[i - 2];
    push(fib, newValue);
    i = i + 1;
  }
  reward fib[-1];
}

echo(fibonacci(10));
"""

_NOOL_CTRL_2 = """\
// Class instantiation, fields, methods, and string concatenation
class Person {
  name: string;
  age: int;

  skill sayHello(): string {
    reward "Hello, my name is " + this.name + " and I am " + this.age + " years old.";
  }
}

stat human = Person("Felix", 20);
echo(human.sayHello());
"""

_NOOL_CTRL_3 = """\
// Encounter/fallback, repeat, and for-range loop with break
skill checkIfEven(number) {
  encounter (number % 2 == 0) {
    reward true;
  } fallback {
    reward false;
  }
}

stat sum = 0;
for (i in 1...10) {
  encounter (checkIfEven(i)) {
    sum = sum + i;
  }
  encounter (i == 8) {
    break;
  }
}
repeat(2) {
  echo(sum);
}
"""

_NOOL_CTRL_4 = """\
// Typed empty array, toInt, toLowerCase, length, and quest
stat items = [string]();
push(items, toLowerCase("NOOL"));
push(items, "lang");
echo(items[0] + ":" + items[1] + ":" + length(items) + ":" + (toInt("7") * 6));
"""

_XA_CTRL_1 = """\
1 .. 3 | x => [1 .. 3 | x * _] >> CSV
"""

_XA_CTRL_2 = """\
f := n -> n <= 0 ? 1 : n * f(n - 1); f(5)
"""

_XA_CTRL_3 = """\
(f -> f(f))(f -> n -> n <= 0 ? 1 : n * f(f)(n - 1))(6)
"""

_XA_CTRL_4 = """\
'{"a": [10, {"b": 30}, 20]}'.$*.a.1.b + 12
"""


SPECS = {
    'turtlepost85010': (
        'turtlepost',
        'TurtlePost dynamic stack-based postfix language (globals &var, @labels, lists {..}, arithmetic/logic/call/ret/print) / CPython WASI',
        'https://github.com/turtlestuff/turtlepost',
        [
            (_TP_CTRL_1, '16\n5\n'),
            (_TP_CTRL_2, '120\n'),
            (_TP_CTRL_3, 'adB|list\n'),
            (_TP_CTRL_4, 'false|-7\n'),
        ],
        [
            '2 add println\n',
            '"unterminated\n',
            'ret\n',
            '@missing jump\n',
        ],
    ),
    'nool85010': (
        'nool',
        'NOOL RPG-themed imperative/OOP language (stat/skill/reward/quest/repeat/for/encounter/fallback/class/echo) / CPython WASI',
        'https://github.com/vahan-gev/nool',
        [
            (_NOOL_CTRL_1, '55\n'),
            (_NOOL_CTRL_2, 'Hello, my name is Felix and I am 20 years old.\n'),
            (_NOOL_CTRL_3, '20\n20\n'),
            (_NOOL_CTRL_4, 'nool:lang:2:42\n'),
        ],
        [
            'echo(undefined_var);\n',
            'stat x = 10 / 0;\n',
            'stat y = 1\n',
        ],
    ),
    'xarpite85010': (
        'xarpite',
        'Xarpite (xa) one-liner functional/pipe language (lambdas ->/=>, ranges .., pipes |, >> CSV, .$* JSON, ternary ?:) / CPython WASI',
        'https://github.com/MirrgieRiana/xarpite',
        [
            (_XA_CTRL_1, '1,2,3\n2,4,6\n3,6,9\n'),
            (_XA_CTRL_2, '120\n'),
            (_XA_CTRL_3, '720\n'),
            (_XA_CTRL_4, '42\n'),
        ],
        [
            'unknown_ident + 1\n',
            '1 / 0\n',
            'f := n -> ;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85010a.py', k], tests, ref)
