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


def _escape_squibbish_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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


def emit_bl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '#import "std/print"\n\n'
        'main :: fn () s32 {\n'
        '    print("%", "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bl84025')


def emit_tegrascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tegrascript84025')


def emit_stele(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'do main\n  write "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nend\n'
    return _make_source(raw, prog, 'stele84025')


def emit_nyasharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nyasharp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'pwint "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'nyasharp84025')


def emit_pactor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pactor wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    expr_str = _escape_c_double(repr(left)) + " + '''" + D + "''' + " + _escape_c_double(repr(right))
    prog = ':print(x--) str "print(" swap + ")" + python;\n"' + expr_str + '" print\n'
    return _make_source(raw, prog, 'pactor84025')


def emit_squibbish(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('squibbish wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main = {|\n  echo "' + _escape_squibbish_double(left) + D + _escape_squibbish_double(right) + '"\n}\ndo main\n'
    return _make_source(raw, prog, 'squibbish84025')


def emit_s101script(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('101Script wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 's101script84025')


wrap = {
    'bl84025': emit_bl,
    'tegrascript84025': emit_tegrascript,
    'stele84025': emit_stele,
    'nyasharp84025': emit_nyasharp,
    'pactor84025': emit_pactor,
    'squibbish84025': emit_squibbish,
    's101script84025': emit_s101script,
}


# ---------------- Controls ----------------

_BL_CTRL_1 = """\
#import "std/print"

HelloWorld :: struct {
    hello: s32;
    world: s32;
};

main :: fn () s32 {
    info :: cast(*TypeInfoStruct) typeinfo(HelloWorld);

    loop i := 0; i < info.members.len; i += 1 {
        print("% ", info.members[i].name);
    }
    print("!!!\\n");

    return 0;
}
"""

_BL_CTRL_2 = """\
#import "std/print"

fib :: fn (n: s32) s32 {
    if n < 2 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

main :: fn () s32 {
    defer print("done\\n");
    acc := 0;
    loop i := 1; i <= 7; i += 1 {
        if i == 4 {
            continue;
        }
        acc += i;
    }
    print("acc=% fib=%\\n", acc, fib(8));
    return 0;
}
"""

_BL_CTRL_3 = """\
#import "std/print"

Point :: struct {
    x: s32;
    y: s32;
};

main :: fn () s32 {
    p := Point.{ x = 3, y = 4 };
    p.x += 2;
    p.y *= 3;
    print("pt=(%,%)\\n", p.x, p.y);
    return 0;
}
"""

_BL_CTRL_4 = """\
#import "std/print"

main :: fn () s32 {
    step :: fn (k: s32) s32 {
        return k * k + 1;
    };
    arr := [2, 3, 5, 7];
    loop i := 0; i < arr.len; i += 1 {
        if i > 2 {
            break;
        }
        print("% ", step(arr[i]));
    }
    print("\\n");
    return 0;
}
"""


_TEGRA_CTRL_1 = """\
#REQUIRE VER 4.0.0
helloWorld = {
    println("hello world!")
}
helloWorld()
println(2 + 2 * 2)
println(2 + (2 * 2))
a = {
    b = b + 1
}
a(b = 5)
println(b)
"""

_TEGRA_CTRL_2 = """\
i = 0
while (i < 5) {
    if (i == 3) {
        break()
    }
    print(i)
    i = i + 1
}
println("")
if (0) {
    println("no")
} .else() {
    println("else-ok")
}
"""

_TEGRA_CTRL_3 = """\
nums = [1, 2, 3].copy()
nums[0] = 69
nums + 4
sum = 0
nums.foreach("x") {
    sum = sum + x
}
println(sum, nums.len(), nums.contains(69), nums.find(3))
bytes = ["BYTE[]", 65, 66, 67]
println(bytes.bytestostr())
"""

_TEGRA_CTRL_4 = """\
d = dict()
d.key = "val"
s = "alpha:beta:gamma"
parts = s.split(":")
sl = parts.slice(1, 2).project()
println(d.key, sl[0], sl[1], !0, !5)
exit()
println("unreachable")
"""


_STELE_CTRL_1 = """\
struct Point
  x : Int
  y : Int
end

fn square
  case {| n |} => n * n
end

fn distance
  case {| a : Point, b : Point |} =>
    let dx = a.x - b.x
    let dy = a.y - b.y
    (square {| n: dx |}) + (square {| n: dy |})
end

fn factorial
  case {| n: 0 |} => 1
  case {| n |} => n * (factorial {| n: n - 1 |})
end

do main
  let origin = Point {| x: 0, y: 0 |}
  let there = Point {| x: 3, y: 4 |}
  print distance {| a: origin, b: there |}
  print factorial {| n: 10 |}
end
"""

_STELE_CTRL_2 = """\
oneof Shape
  Circle { radius : Int }
  Rect { width : Int, height : Int }
  Point
end

fn area
  case Circle {| radius |} => radius * radius * 3
  case Rect {| width, height |} => width * height
  case Point => 0
end

do main
  print area (Circle {| radius: 4 |})
  print area (Rect {| width: 5, height: 6 |})
  print area Point
end
"""

_STELE_CTRL_3 = """\
fn magnitude_sq
  case {| x, y |} => x * x + y * y
end

fn collatz_step
  case {| n |} =>
    let half = n / 2
    match half * 2 == n
      case 1 => n / 2
      case 0 => n * 3 + 1
    end
end

do main
  print magnitude_sq {| x: 3, y: 4 |}
  print magnitude_sq {| x: 1, y: 2, z: 3 |}
  print collatz_step {| n: 7 |}
  print collatz_step {| n: 8 |}
end
"""

_STELE_CTRL_4 = """\
fn female
  case {| n: 0 |} => 1
  case {| n |} => n - (male {| n: female {| n: n - 1 |} |})
end

fn male
  case {| n: 0 |} => 0
  case {| n |} => n - (female {| n: male {| n: n - 1 |} |})
end

do main
  write "F5="
  print female {| n: 5 |}
  write "M5="
  print male {| n: 5 |}
end
"""


_NYASHARP_CTRL_1 = """\
// Hello and uwuify
pwint "Hello World!";
pwint uwuify("Hello World!");
"""

_NYASHARP_CTRL_2 = """\
>.< a o/ 8;
>.< b o/ 4;
pwint a +.+ b;
pwint a -.- b;
pwint a +.* b;
pwint a -.* b;
pwint a \\o/ b;
pwint a _o_ b;
pwint a /o/ b;
pwint a \\o\\ b;
"""

_NYASHARP_CTRL_3 = """\
:D fib(n) :>
  ^u^ (n _o/ 1) c: n;
  c: fib(n -.- 1) +.+ fib(n -.- 2);
<:

>.< a o/ 10;
>.< b o/ 0;
^u^ (a \\o\\ b) pwint uwuify("10 is bigger than 0"); ^e^ pwint uwuify("Or not..");
pwint fib(7);
"""

_NYASHARP_CTRL_4 = """\
>.< sum o/ 0;
^o^ (>.< i o/ 0; i /o/ 5; i o/ i +.+ 1) :>
  sum o/ sum +.+ i;
<:
pwint sum;

>.< k o/ 0;
^w^ (k /o/ 3) :>
  k o/ k +.+ 1;
  pwint k;
<:
"""


_PACTOR_CTRL_1 = """\
:print(x--) str "print(" swap + ")" + python;
:recur(x--y) 1 - dup 0 > [dup print recur] when;
10 recur
"""

_PACTOR_CTRL_2 = """\
:print(x--) str "print(" swap + ")" + python;
:fact(n--f) dup 1 > [dup 1 - fact *] when;
5 fact print
"""

_PACTOR_CTRL_3 = """\
:print(x--) str "print(" swap + ")" + python;
3 4 + 2 * print
10 3 > ["'yes'" print] ["'no'" print] if
"""

_PACTOR_CTRL_4 = """\
:print(x--) str "print(" swap + ")" + python;
:sq(x--y) dup * ;
5 6 [sq] dip print print
"""


_SQUIBBISH_CTRL_1 = """\
fn hello_world ={ a | echo hello world }
fn printAndDo = { a |
  echo $a
  do $a
}
do printAndDo hello_world
"""

_SQUIBBISH_CTRL_2 = """\
fn count_toten_by_two_with_varname = {|
  for 0..10..2 each {
    echo $each
  }
}
do count_toten_by_two_with_varname
"""

_SQUIBBISH_CTRL_3 = """\
fn sayhelloifone = { argument |
  branch argument {
    1 { echo hello }
    * {
      echo fallback $argument
    }
  }
}
do sayhelloifone 2
do sayhelloifone 1
"""

_SQUIBBISH_CTRL_4 = """\
fn myfunction = { a |
  for 1..4 {
    br { $a = $it {
        echo match-$a
      } 1 {
        echo miss-$it
      }
    }
  }
}
do myfunction 3
"""


_S101_CTRL_1 = """\
-- ChangeMaker using symbols
function USChangeMaker(cents):
    if(cents > 99):
        cents = 99;
    else:
        cents = cents
    ;

    let quarters = 0
    let dimes = 0
    let nickels = 0
    let pennies = 0

    loopWhile(cents >= 25):
        quarters += 1
        cents -= 25;

    loopWhile(cents >= 10):
        dimes += 1
        cents -= 10;

    loopWhile(cents >= 5):
        nickels += 1
        cents -= 5;

    loopWhile(cents >= 1):
        pennies += 1
        cents -= 1;

    return quarters + " " + dimes + " " + nickels + " " + pennies;

print(USChangeMaker(87))
"""

_S101_CTRL_2 = """\
// ChangeMaker using word operators
function USChangeMaker(cents):
    if(cents greaterThan 99):
        cents gets 99
    else:
        cents gets cents
    ;

    let quarters gets 0
    let dimes gets 0
    let nickels gets 0
    let pennies gets 0

    loopWhile(cents greaterOrEq 25):
        1 addedTo quarters
        25 subtractedFrom cents
    ;

    loopWhile(cents greaterOrEq 10):
        1 addedTo dimes
        10 subtractedFrom cents
    ;

    loopWhile(cents greaterOrEq 5):
        1 addedTo nickels
        5 subtractedFrom cents
    ;

    loopWhile(cents greaterOrEq 1):
        1 addedTo pennies
        1 subtractedFrom cents
    ;

    return quarters + " " + dimes + " " + nickels + " " + pennies
;

print(USChangeMaker(142))
"""

_S101_CTRL_3 = """\
object Shape:
    name: "circle"
    radius: 3
;
print(Shape.name)
let x = (10 * (3 ^ 2)) / 2
print(x)
"""

_S101_CTRL_4 = """\
function fact(n):
    if(n lessOrEq 1):
        return 1
    else:
        return n * fact(n - 1)
    ;
;
print(fact(6))
let y = 0
loopWhile(y lessThan 10):
    1 addedTo y
    if(y equals 4):
        break
    ;
;
print(y)
"""


SPECS = {
    'bl84025': (
        'bl',
        'Biscuit Language JAI-inspired imperative language (#import, struct, typeinfo/cast, fn, loop, if/else, defer, print) / CPython WASI',
        'https://github.com/biscuitlang/bl',
        [
            (_BL_CTRL_1, 'hello world !!!\n'),
            (_BL_CTRL_2, 'acc=24 fib=21\ndone\n'),
            (_BL_CTRL_3, 'pt=(5,12)\n'),
            (_BL_CTRL_4, '5 10 26 \n'),
        ],
        [
            'foo :: fn () s32 { return 0; }\n',
            'main :: fn () s32 { print("%", missing_var); return 0; }\n',
            'main :: fn () s32 { print("%"); return 0; }\n',
        ],
    ),
    'tegrascript84025': (
        'TegraScript',
        'TegraExplorer scripting language (global vars, curly blocks, left-to-right no-precedence ops, Array/ByteArray/Dict, if/.else, while, foreach, print/println) / CPython WASI',
        'https://github.com/suchmememanyskill/TegraScript',
        [
            (_TEGRA_CTRL_1, 'hello world!\n8\n6\n6\n'),
            (_TEGRA_CTRL_2, '012\nelse-ok\n'),
            (_TEGRA_CTRL_3, '78 4 1 2\nABC\n'),
            (_TEGRA_CTRL_4, 'val beta gamma 1 0\n'),
        ],
        [
            'a = [1, 2, 3]\na[0] = 9\n',
            'print(missing_var)\n',
            'print(1 + "bad")\n',
        ],
    ),
    'stele84025': (
        'stele',
        'Stele structural pattern-matching language (struct, oneof sum types, fn case {| pat |} => body, match/case, let, do main, print/write) / CPython WASI',
        'https://github.com/SamuelSchlesinger/stele',
        [
            (_STELE_CTRL_1, '25\n3628800\n'),
            (_STELE_CTRL_2, '48\n30\n0\n'),
            (_STELE_CTRL_3, '25\n5\n22\n4\n'),
            (_STELE_CTRL_4, 'F5=3\nM5=3\n'),
        ],
        [
            'fn f case {| n |} => n end\n',
            'fn f case {| n: 0 |} => 1 end\ndo main print f {| n: 2 |} end\n',
            'fn f case {| x, y |} => x + y end\ndo main print f {| x: 1 |} end\n',
        ],
    ),
    'nyasharp84025': (
        'nyasharp',
        'Nyasharp emoticon-token esoteric language (>.< var o/ val, twue/fawse, +.+/-.-/+.* /-.*, \\o/_o_, :D fn :> c: <:, ^u^/^e^/^o^/^w^, pwint, uwuify) / CPython WASI',
        'https://github.com/AI-nsley69/nyasharp',
        [
            (_NYASHARP_CTRL_1, 'Hello World!\nHewwo Wowwd!\n'),
            (_NYASHARP_CTRL_2, '12\n4\n32\n2\nfalse\ntrue\nfalse\ntrue\n'),
            (_NYASHARP_CTRL_3, '10 is biggew than 0\n13\n'),
            (_NYASHARP_CTRL_4, '10\n1\n2\n3\n'),
        ],
        [
            'pwint unknown_var;\n',
            '>.< a 5;\n',
            '^w^ (twue) :> pwint 1;\n',
        ],
    ),
    'pactor84025': (
        'pactor',
        'Pactor Forth/Factor-like concatenative language on Python (:word(in--out) ... ;, dup/swap/drop/dip, [ ... ] quotations, when/if, str, python) / CPython WASI',
        'https://github.com/kstrempel/pactor',
        [
            (_PACTOR_CTRL_1, '9\n8\n7\n6\n5\n4\n3\n2\n1\n'),
            (_PACTOR_CTRL_2, '120\n'),
            (_PACTOR_CTRL_3, '14\nyes\n'),
            (_PACTOR_CTRL_4, '6\n25\n'),
        ],
        [
            'dup\n',
            'nonexistent_word\n',
            ':unclosed(x--y) 1 +\n',
        ],
    ),
    'squibbish84025': (
        'Squibbish',
        'Squibbish Kotlin-inspired bash-targeting scripting language (fn name = { arg | ... }, do calls, let, $var, for a..b..step, branch/br, echo) / CPython WASI',
        'https://github.com/patbeagan1/Squibbish',
        [
            (_SQUIBBISH_CTRL_1, 'hello_world\nhello world\n'),
            (_SQUIBBISH_CTRL_2, '0\n2\n4\n6\n8\n10\n'),
            (_SQUIBBISH_CTRL_3, 'fallback 2\nhello\n'),
            (_SQUIBBISH_CTRL_4, 'miss-1\nmiss-2\nmatch-3\nmiss-4\n'),
        ],
        [
            'do nonexistent_fn\n',
            'fn broken = {| echo "hi"\n',
            'echo "unclosed\n',
        ],
    ),
    's101script84025': (
        '101Script',
        '101Script beginner-friendly dynamically-typed scripting language (const/let/gets, addedTo/equals/lessThan, if/else, loopWhile, function, object, print) / CPython WASI',
        'https://github.com/brettderham/101Script',
        [
            (_S101_CTRL_1, '3 1 0 2\n'),
            (_S101_CTRL_2, '3 2 0 4\n'),
            (_S101_CTRL_3, 'circle\n45\n'),
            (_S101_CTRL_4, '720\n4\n'),
        ],
        [
            'let print = "print"\n',
            'function multiply(x): return x * y ;\nprint(multiply(2))\n',
            'let y = "string"\nlet x = 5\nprint(x * y)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84025a.py', k], tests, ref)
