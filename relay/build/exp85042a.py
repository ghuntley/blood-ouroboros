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


def emit_dialect(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dialect wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "say '" + _escape_py_str(left) + D + _escape_py_str(right) + "'\n"
    return _make_source(raw, prog, 'dialect85042')


def emit_dymelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DymeLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'dymelang85042')


def emit_jorth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lparts = left.split('"')
    rparts = right.split('"')
    chunks = []
    for seg in lparts[:-1]:
        if seg:
            chunks.append('." ' + seg + '" ')
        chunks.append('34 emit ')
    chunks.append('." ' + lparts[-1] + D + rparts[0] + '"')
    for seg in rparts[1:]:
        chunks.append(' 34 emit')
        if seg:
            chunks.append(' ." ' + seg + '"')
    prog = ''.join(chunks) + '\n'
    return _make_source(raw, prog, 'jorth85042')


def emit_mdl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'modellang85042')


wrap = {
    'dialect85042': emit_dialect,
    'dymelang85042': emit_dymelang,
    'jorth85042': emit_jorth,
    'modellang85042': emit_mdl,
}


# --- Positive controls & negative checks ---

_DIALECT_CTRL_1 = """\
// Variables, constants, conditionals, and string interpolation
set name to "John"
the age is 25
fix limit to 18
say "Hello, {name}!"
if age > limit, then
    say "Adult"
otherwise
    say "Minor"
done
"""

_DIALECT_CTRL_2 = """\
note: Functions, recursion, and repeat loops
to fact(n) do
    if n <= 1, then
        give back 1
    done
    give back n * fact(n - 1)
done
set total to 0
repeat 4 times
    set total to total + 5
done
say fact(5) + total
"""

_DIALECT_CTRL_3 = """\
// Lists, loops, and stdlib
set nums to [3, 1, 4, 1, 5]
set acc to 0
for each x in nums
    set acc to acc + x
done
set data to json_parse('{"lang": "dialect", "ok": true}')
say upper(data["lang"]) + ":" + acc + ":" + sum(sort(nums))
"""

_DIALECT_CTRL_4 = """\
// Classes, inheritance, and error handling
a Animal is defined as:
    has: name, sound
    to init(name, sound) do
        set this.name to name
        set this.sound to sound
    done
    to speak() do
        say this.name + " says " + this.sound
    done
done

a Dog inherits from Animal:
    to fetch() do
        say this.name + " fetches!"
    done
done

set rex to new Dog("Rex", "Woof")
rex.speak()
rex.fetch()

be careful when:
    set x to 10 / 0
if something fails as err:
    say "caught"
done
"""

_DYMELANG_CTRL_1 = """\
// Variables, functions (called with and without parens), and arithmetic
let x = 2;
x = x + 4;
let add = fn a, b {
    return a + b;
};
writeln(add(x, 10));
let y = add 3, 5;
writeln y;
"""

_DYMELANG_CTRL_2 = """\
/* Unique operators: -->, ::, ->, -?> */
let r = 0 --> 5;
let hits = 0;
for idx, num :: r {
    if num :: [1, 3, 4] {
        hits = hits + idx;
    }
}
let n = "42" -> (int);
let ok = ("42" -?> (int)) == false;
writeln(hits + ":" + n + ":" + ok + ":" + String.Length("Dyme"));
"""

_DYMELANG_CTRL_3 = """\
// Structs, enums, and classes
type Point = x, y;
type IpAddress = V4 | V6;
let p = new Point { x: 2, y: 10 };
let ip = IpAddress.V4;

class Box(w, h) = {
    let area = w * h;
    this.ctor = fn {
        writeln("box:" + area);
    }
    this.scale = fn k {
        return area * k;
    }
}

let b = new Box(3, 4);
writeln(ip + ":" + b.scale(2));
writeln(p);
"""

_DYMELANG_CTRL_4 = """\
// Recursive Fibonacci and else-if control flow
let fib = fn n {
    if n <= 1 {
        return n;
    } else if n == 2 {
        return 1;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
};
writeln(fib(8));
"""

_JORTH_CTRL_1 = """\
: foo  100 + ;
5 2 + 10 * .
1000 foo foo .
33 119 111 87 emit emit emit emit cr
"""

_JORTH_CTRL_2 = """\
1 2 3 dup . . . .
1 2 3 4 swap . . . .
1 2 3 over . . . .
1 2 3 rot . . .
"""

_JORTH_CTRL_3 = """\
: fizz?  3 mod 0 = dup if ." Fizz" then ;
: buzz?  5 mod 0 = dup if ." Buzz" then ;
: fizz-buzz?  dup fizz? swap buzz? or invert ;
: do-fizz-buzz  16 1 do cr i fizz-buzz? if i . then loop ;
do-fizz-buzz
"""

_JORTH_CTRL_4 = """\
variable balance
123 balance !
50 balance +!
balance ?
42 constant answer
2 answer * .
variable numbers 3 cells allot
: number  ( offset -- addr )  cells numbers + ;
10 0 number ! 20 1 number ! 30 2 number ! 40 3 number !
2 number ?
"""

_MDL_CTRL_1 = """\
// Declarations, arithmetic, string concatenation, and custom step/until loop
int sum = 0;
for int i = 0 step ++i until i == 5 do
{
    sum = sum + i;
}
string tag = "sum=";
bool eq = "Hello" == "Hello";
writeline(tag, sum, ":", eq);
"""

_MDL_CTRL_2 = """\
/* Nested loops, continue/break, and if/else */
int acc = 0;
int j = 0;
while (j < 6) {
    ++j;
    if (j == 3) continue;
    if (j == 5) break;
    acc = acc + j;
}
int d = 10;
do {
    d = d - 3;
} while (d > 4);
writeline(acc, "-", d);
"""

_MDL_CTRL_3 = """\
// Switch-case, C-style for loop, and goto
int total = 0;
for (int k = 1; k <= 3; k++) {
    switch (k) {
        case 1:
            total = total + 10;
            break;
        case 2:
            total = total + 20;
            break;
        default:
            total = total + 5;
            break;
    }
}
goto done_lbl;
total = 999;
done_lbl:
write("total=");
writeline(total);
"""

_MDL_CTRL_4 = """\
// Real arithmetic, postfix++/--, and logical not
real r = 2.5;
int a = 4;
int b = a++;
bool flag = not false;
writeline(r * 2.0, ":", b, ":", a, ":", flag);
"""


SPECS = {
    'dialect85042': (
        'dialect',
        'Dialect English-syntax interpreted language (set..to, the..is, fix, say, if/otherwise/done, while/for each/repeat, to/give back, classes, try/catch) / CPython WASI',
        'https://github.com/Atum246/dialect',
        [
            (_DIALECT_CTRL_1, 'Hello, John!\nAdult\n'),
            (_DIALECT_CTRL_2, '140\n'),
            (_DIALECT_CTRL_3, 'DIALECT:14:14\n'),
            (_DIALECT_CTRL_4, 'Rex says Woof\nRex fetches!\ncaught\n'),
        ],
        [
            'say missing_var\n',
            'fix pi to 3\nset pi to 4\n',
            'if true, then\n    say "unclosed"\n',
        ],
    ),
    'dymelang85042': (
        'DymeLang',
        'DymeLang ANTLR4-style dynamic language (let, fn, parens-optional calls, if/else, for..::, -->/->/-?>/::, type structs/enums, classes, writeln) / CPython WASI',
        'https://github.com/meltedot/DymeLang',
        [
            (_DYMELANG_CTRL_1, '16\n8\n'),
            (_DYMELANG_CTRL_2, '8:42:true:4\n'),
            (_DYMELANG_CTRL_3, 'box:12\nIpAddress.V4:24\nPoint: {\n  x: 2,\n  y: 10\n}\n'),
            (_DYMELANG_CTRL_4, '21\n'),
        ],
        [
            'writeln(unknown_ident);\n',
            'let x = 1\nwriteln(x);\n',
            'let r = "bad" --> 5;\n',
        ],
    ),
    'jorth85042': (
        'jorth',
        'Jorth Forth-inspired stack-based language (:..;, dup/drop/swap/over/rot, ./emit/cr/."..", if/else/then, do/i/loop, variable/constant/!/@/?/+!/cells/allot) / CPython WASI',
        'https://github.com/syswraith/jorth',
        [
            (_JORTH_CTRL_1, '70 1200 Wow!\n'),
            (_JORTH_CTRL_2, '3 3 2 1 3 4 2 1 2 3 2 1 1 3 2 '),
            (_JORTH_CTRL_3, '\n1 \n2 \nFizz\n4 \nBuzz\nFizz\n7 \n8 \nFizz\nBuzz\n11 \nFizz\n13 \n14 \nFizzBuzz'),
            (_JORTH_CTRL_4, '173 84 30 '),
        ],
        [
            '1 2 3 + + + .\n',
            ': unclosed 1 2 +\n',
            'unknownword .\n',
        ],
    ),
    'modellang85042': (
        'Model-Language-Interpreter',
        'Model Language Interpreter statically-typed RPN-style imperative language (int/real/string/bool, ++/--, and/or/not, if/else, switch, while/do-while/for..step..until..do, break/continue/goto, write/writeline) / CPython WASI',
        'https://github.com/Kintobor1370/Model-Language-Interpreter',
        [
            (_MDL_CTRL_1, 'sum=10:true\n'),
            (_MDL_CTRL_2, '7-4\n'),
            (_MDL_CTRL_3, 'total=35\n'),
            (_MDL_CTRL_4, '5.0:4:5:true\n'),
        ],
        [
            'int x = "wrong_type";\n',
            'writeline(undeclared_var);\n',
            'goto missing_label;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85042a.py', k], tests, ref)
