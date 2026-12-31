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


def _escape_canto(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '`':
            out.append('\\`')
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


def emit_ko(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'fn main = println "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    else:
        left, right = raw.split(D)
        prog = 'fn main = print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'ko84057')


def emit_logiscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LogiScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'logiscript84057')


def emit_canto(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'write "' + _escape_canto(left) + D + _escape_canto(right) + '"\n'
    else:
        left, right = raw.split(D)
        prog = (
            'let Writef write.edit { .end: "" }\n'
            'Writef "' + _escape_canto(left) + D + _escape_canto(right) + '"\n'
        )
    return _make_source(raw, prog, 'canto84057')


def emit_setsuna(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Setsuna wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'setsuna84057')


def emit_sblang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_lines = left.split('\n')
    right_lines = right.split('\n')
    lines = ['new s']
    for seg in left_lines[:-1]:
        lines.append('string s ' + seg)
        lines.append('addkeep newline s')
        lines.append('out s')
    mid = left_lines[-1] + D + right_lines[0]
    lines.append('string s ' + mid)
    if len(right_lines) > 1:
        lines.append('addkeep newline s')
    lines.append('out s')
    for seg in right_lines[1:-1]:
        lines.append('string s ' + seg)
        lines.append('addkeep newline s')
        lines.append('out s')
    if len(right_lines) > 1 and right_lines[-1] != '':
        lines.append('string s ' + right_lines[-1])
        lines.append('out s')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'sblang84057')


wrap = {
    'ko84057': emit_ko,
    'logiscript84057': emit_logiscript,
    'canto84057': emit_canto,
    'setsuna84057': emit_setsuna,
    'sblang84057': emit_sblang,
}


# --- Positive controls & negative checks ---

_KO_CTRL_1 = """\
# README ADT List + recursive map + lambda + inspect
type List a = Cons a (List a) | Nil

fn map f lst =
  match lst
    Cons x rest => Cons (f x) (map f rest)
    Nil => Nil

fn main =
  let xs = Cons 1 (Cons 2 (Cons 3 Nil))
  let doubled = map (\\x -> x * 2) xs
  inspect doubled
"""

_KO_CTRL_2 = """\
# Pattern matching, ? error propagation, and |> pipes
fn parse_pos n =
  if n > 0 then Ok n else Err "nonpos"

fn sum_pair a b =
  let x = (parse_pos a)?
  let y = (parse_pos b)?
  Ok (x + y)

fn double x = x * 2

fn main =
  let r1 = sum_pair 3 4
  let r2 = sum_pair 3 0
  match r1
    Ok v => println (v |> double)
    Err e => println e
  match r2
    Ok v => println v
    Err e => println e
"""

_KO_CTRL_3 = """\
# Currying, partial application, and boolean logic
fn add a b c = a + b + c

fn in_band x lo hi = (x >= lo) and (x <= hi) and (not (x == 0))

fn main =
  let add5 = add 5
  let add5_10 = add5 10
  println (add5_10 27)
  if in_band 12 10 20 then println "yes" else println "no"
"""

_KO_CTRL_4 = """\
# Explicit ref mutation, tuples, and records
fn main =
  let box = ref 10
  box := !box + 5
  let pt = { x = !box, y = 20 }
  let pair = (pt.x, pt.y)
  let (a, b) = pair
  println (a + b)
"""

_LOGI_CTRL_1 = """\
# Primes < 20 from README
SET @MY_CHANNEL, 1

SET @IS_PRIME, {dest, number
    SET @factor, 2
    CATCH dest, MY_CHANNEL, {
        LOOP {
            IF factor >= number, {
                THROW MY_CHANNEL, TRUE
            }
            IF number % factor == 0, {
                THROW MY_CHANNEL, FALSE
            }
            SET factor, factor + 1
        }
    }
}

SET @number, 2
CATCH @bupkis, MY_CHANNEL, {
    LOOP {
        IF number >= 20, {
            THROW MY_CHANNEL
        }
        IF IS_PRIME(number), {
            PRINT number
        }
        SET number, number + 1
    }
}
"""

_LOGI_CTRL_2 = """\
# Selection sort from README
SET @numberList, [20, 15, 300, 4, 50, 0]

PRINT "Before sorting:"
PRINT numberList

SET @ITERATE, {startIndex, endIndex, HANDLE
    SET @BREAK_CHANNEL, 1
    SET @index, startIndex
    CATCH @dummy, BREAK_CHANNEL, {
        LOOP {
            IF index >= endIndex, {
                THROW BREAK_CHANNEL
            }
            HANDLE index
            SET index, index + 1
        }
    }
}

ITERATE 0, SIZE(numberList) - 1, {index1
    SET @minNumberIndex, index1
    SET @minNumber, numberList[minNumberIndex]
    ITERATE index1 + 1, SIZE(numberList), {index2
        SET @tempNumber, numberList[index2]
        IF tempNumber < minNumber, {
            SET minNumberIndex, index2
            SET minNumber, tempNumber
        }
    }
    SET numberList[minNumberIndex], numberList[index1]
    SET numberList[index1], minNumber
}

PRINT "After sorting:"
PRINT numberList
"""

_LOGI_CTRL_3 = """\
# Expression calls, TYPE/CONVERT/RESIZE, and char literals
SET @CALCULATE, {dest, x, y
    SET dest, x + y * 2
}
PRINT CALCULATE(3, 4)

SET @msg, "hi"
RESIZE msg, 4
SET msg[2], '!'
SET msg[3], 'Z'
PRINT msg
TYPE @t, msg
PRINT t == STRING_TYPE
CONVERT @num, "42", NUMBER_TYPE
PRINT num + 8
"""

_LOGI_CTRL_4 = """\
# Bitwise, logical XOR, and pass-by-reference
SET @INCREMENT, {num
    SET num, num + 1
}
SET @count, 1
INCREMENT count
PRINT count
SET @bits, (5 & 3) | (1 << 3)
PRINT bits
SET @flag, (TRUE ^^ FALSE) && !(FALSE || FALSE)
PRINT flag
"""

_CANTO_CTRL_1 = """\
~ Poetic if/or/else, backtick interpolation, and keyword reshaping
let lovely 10
let season "summer"

if lovely > 5 {
    write "Thou art more lovely than a `season` day"
} or lovely = 5 {
    write "Equinox"
} else {
    write "Rough winds"
}

let Writef write.edit { .end: "" }
Writef "hello "
write "world"
"""

_CANTO_CTRL_2 = """\
~~
  Block comment: .edit and when pattern matching
~~
let permissions 644
permissions.edit { 755 }
permissions.edit { . - 55 }
write permissions

let score 82
when score {
    > 90: { write "A" }
    > 75: { write "B" }
    . > 60 and . < 70: { write "C" }
    _: { write "F" }
}

let greeting "hi"
when greeting {
    "hi": { write "casual" }
    "hello": { write "formal" }
    _: { write "unknown" }
}
"""

_CANTO_CTRL_3 = """\
~ Functions, type annotations, loop N, and while loop
let square(x) {
    return x * x
}

let hypot2(a, b) {
    return square(a) + square(b)
}

let scale(x: double, k): double {
    return x * k
}

write hypot2(3, 4)
write scale(3, 2)

let acc 0
let pulse 0
loop 4 {
    pulse.edit { . + 1 }
    if pulse = 2 { continue }
    acc.edit { . + pulse }
}
write acc

let i 0
if i < 3 | loop {
    i.edit { . + 1 }
    if i = 2 { break }
}
write i
"""

_CANTO_CTRL_4 = """\
~ Custom array types and indexing
let MString type.edit { .name: "string", .is_many: true }
let words :MString ["Hello", "Array"]
write words[0]
write words[1]
"""

_SETSUNA_CTRL_1 = """\
// Recursive factorial with pattern matching from README
fn factorial(n) {
    match n {
        0 => 1,
        _ => n * factorial(n - 1)
    }
}

print(factorial(10))
"""

_SETSUNA_CTRL_2 = """\
// ADTs and record destructuring from README
type Option { Some(x), None }
type Tree { Leaf(x), Node(left, right) }

fn tree_sum(tree) {
    match tree {
        Leaf(x) => x,
        Node(l, r) => tree_sum(l) + tree_sum(r)
    }
}

let t = Node(Node(Leaf(1), Leaf(2)), Leaf(3))
print(tree_sum(t))

let person = { name: "Alice", age: 30 }
fn greet(p) {
    match p {
        { name: n, age: a } => println("Hello, " + n + "!")
    }
}
greet(person)
"""

_SETSUNA_CTRL_3 = """\
// Lambdas and prelude higher-order functions
let numbers = range(1, 6)
let doubled = map((x) => x * 2, numbers)
let evens = filter((x) => x % 2 == 0, numbers)
let total = fold((acc, x) => acc + x, 0, doubled)

print(doubled)
print(evens)
print(total)
"""

_SETSUNA_CTRL_4 = """\
// Modules and string/list builtins
module Math {
    fn square(x) => x * x
    fn cube(x) => x * x * x
}

print(Math.square(5))
print(Math.cube(3))
println(uppercase(join(reverse(split("a,b,c", ",")), "-")))
"""

_SBLANG_CTRL_1 = """\
# Variables, string, addkeep newline, and out
new a,b
string a Hello world!
addkeep newline a
out a
string b SBLang ok
addkeep newline b
out b
"""

_SBLANG_CTRL_2 = """\
# Concatenation with appendvar
new a,b,c
string a foo
string b bar
string c !
appendvar a b
appendvar a c
addkeep newline a
out a
out b
addkeep newline b
string b 
appendvar b c
"""

_SBLANG_CTRL_3 = """\
# Procedures with define/d/end and call
define greet
d new tmp
d string tmp Hello, 
d appendvar tmp who
d addkeep newline tmp
d out tmp
d end

new who
string who SBLang
call greet
string who World
call greet
"""

_SBLANG_CTRL_4 = """\
# Multiple new lists + getchar (empty EOF) + appendvar
new x,y,z
string x head:
getchar y
string z tail
appendvar x y
appendvar x z
addkeep newline x
out x
"""


SPECS = {
    'ko84057': (
        'ko-language',
        'Kō minimal eager purely functional language (type ADTs/fn currying/match =>/let/if-then-else/lambdas/|>/ref/!/println/inspect) / CPython WASI',
        'https://github.com/Adjanour/ko-language',
        [
            (_KO_CTRL_1, '[2, 4, 6]\n'),
            (_KO_CTRL_2, '14\nnonpos\n'),
            (_KO_CTRL_3, '42\nyes\n'),
            (_KO_CTRL_4, '35\n'),
        ],
        [
            'fn main = println missing_var\n',
            'fn helper x = x + 1\n',
            'type Color = Red | Blue\nfn main =\n  match Red\n    Blue => println "b"\n',
            'fn main = println (Err "boom"?)\n',
        ],
    ),
    'logiscript84057': (
        'logiscript',
        'LogiScript minimalist scripting language (numbers/strings/lists/closures/pass-by-ref @var/IF/LOOP/THROW/CATCH/PRINT) / CPython WASI',
        'https://github.com/ostracod/logiscript',
        [
            (_LOGI_CTRL_1, '2\n3\n5\n7\n11\n13\n17\n19\n'),
            (_LOGI_CTRL_2, 'Before sorting:\n[20, 15, 300, 4, 50, 0]\nAfter sorting:\n[0, 4, 15, 20, 50, 300]\n'),
            (_LOGI_CTRL_3, '11\nhi!Z\n1\n50\n'),
            (_LOGI_CTRL_4, '2\n9\n1\n'),
        ],
        [
            'PRINT missing_var\n',
            'THROW 1, "uncaught"\n',
            'PRINT "abc" + 1\n',
            'SET @xs, [1, 2]\nPRINT xs[5]\n',
        ],
    ),
    'canto84057': (
        'canto',
        'Canto poetic keyword-reshaping language (let/.edit/backtick interpolation/if-or-else/loop/when/write) / CPython WASI',
        'https://github.com/Cyrus-Gahatraj/canto',
        [
            (_CANTO_CTRL_1, 'Thou art more lovely than a summer day\nhello world\n'),
            (_CANTO_CTRL_2, '700\nB\ncasual\n'),
            (_CANTO_CTRL_3, '25\n6.000000\n8\n2\n'),
            (_CANTO_CTRL_4, 'Hello\nArray\n'),
        ],
        [
            'write missing_var\n',
            'x.edit { 1 }\n',
            'break\n',
            '~~ unterminated comment\nwrite "hi"\n',
        ],
    ),
    'setsuna84057': (
        'setsuna-lang',
        'Setsuna functional language (fn/ADTs/match/records/tuples/lists/modules/lambdas/prelude/print/println) / CPython WASI',
        'https://github.com/FujiwaraChoki/setsuna-lang',
        [
            (_SETSUNA_CTRL_1, '3628800\n'),
            (_SETSUNA_CTRL_2, '6\nHello, Alice!\n'),
            (_SETSUNA_CTRL_3, '[2, 4, 6, 8, 10]\n[2, 4]\n30\n'),
            (_SETSUNA_CTRL_4, '25\n27\nC-B-A\n'),
        ],
        [
            'print(unknown_var)\n',
            'match 3 { 0 => print("zero") }\n',
            'fn add(a, b) => a + b\nprint(add(1))\n',
            'module M { fn a() => 1 }\nprint(M.b())\n',
        ],
    ),
    'sblang84057': (
        'SBLang',
        'SBLang imperative string & procedure language (new/string/addkeep newline/appendvar/out/getchar/define-d-end/call) / CPython WASI',
        'https://github.com/Hiyoteam/SBLang',
        [
            (_SBLANG_CTRL_1, 'Hello world!\nSBLang ok\n'),
            (_SBLANG_CTRL_2, 'foobar!\nbar'),
            (_SBLANG_CTRL_3, 'Hello, SBLang\nHello, World\n'),
            (_SBLANG_CTRL_4, 'head:tail\n'),
        ],
        [
            'out missing_var\n',
            'define foo\nd new x\n',
            'call missing_fn\n',
            'unknown_cmd x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84057a.py', k], tests, ref)
