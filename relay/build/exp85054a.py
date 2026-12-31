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


def _escape_fors_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit_layman(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Layman wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'layman85054')


def _unibold_emit_literal(s):
    out = []
    buf = []
    for ch in s:
        if ch == '"':
            if buf:
                out.append('$"' + ''.join(buf) + '"')
                buf.clear()
            out.append('$<0x#> $~34~ $<0x01> $#\'')
        elif ch == '\n':
            if buf:
                out.append('$"' + ''.join(buf) + '"')
                buf.clear()
            out.append('$N')
        else:
            buf.append(ch)
    if buf:
        out.append('$"' + ''.join(buf) + '"')
    return ''.join(out)


def emit_unibold(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '!s<8> $<0x01> '
        + _unibold_emit_literal(left)
        + '$"' + D + '"'
        + _unibold_emit_literal(right)
        + ' $<0x00>\n'
    )
    return _make_source(raw, prog, 'unibold85054')


def emit_fors(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fors wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_fors_str(left) + D + _escape_fors_str(right) + '" >> print\n'
    return _make_source(raw, prog, 'fors85054')


wrap = {
    'layman85054': emit_layman,
    'unibold85054': emit_unibold,
    'fors85054': emit_fors,
}


# --- Positive controls & negative checks ---

_LAYMAN_CTRL_1 = """\
# Basic variables, arithmetic, and printing (README test_001 & hello)
print 'Hello, World!'
the variable name of type String is 'Layman'
print 'Hello, ' + name
the variable x of type Number is 5
the variable y of type Number is 10
print the variable x
print the variable y
"""

_LAYMAN_CTRL_2 = """\
# Functions and conditionals (README test_002)
define function check_temperature that takes temperature as Number and activity as String and returns Bool
  if temperature is less than 60 then
    print "swimming is not recommended due to cold weather"
    return false
  else if temperature is greater than 74 then
    print "the activity is suitable for warm weather"
    return true
  else
    print "an error in the temperature reading"
    return false
  end if

define function current_temperature that takes dummy as Number and returns Number
  return 70

the variable dummy_value of type Number is 0
the variable temperature of type Number is call function current_temperature with argument dummy_value
the variable activity of type String is "swimming"
the variable is_suitable of type Bool is call function check_temperature with argument temperature and argument activity
print is_suitable
"""

_LAYMAN_CTRL_3 = """\
# Lists, iteration, and tests (README test_162)
test "list creation and indexing"
    the variable my_list is a list containing 10, 20, 30
    print my_list
    the variable first_item is item 1 of my_list
    expect first_item is 10
end test

test "list iteration"
    the variable numbers is a list containing 1, 2, 3
    the variable sum is 0
    for each num in numbers do
        the variable sum is sum + num
    end for
    expect sum is 6
    print sum
end test
"""

_LAYMAN_CTRL_4 = """\
# OOP and error handling (README test_oop_005 & test_try_catch_div_zero)
define class BankAccount that has
  property balance of type Number
  property owner of type Text

  define function deposit that takes amount as Number and returns Void
    the variable current of type Number is get balance from self
    set balance in self to current plus amount

  define function withdraw that takes amount as Number and returns Void
    the variable current of type Number is get balance from self
    set balance in self to current minus amount

the variable account of type BankAccount is a new BankAccount with
  balance which is 1000
  owner which is 'John Doe'

call function deposit on account with amount 250
call function withdraw on account with amount 100
call function withdraw on account with amount 100
print get balance from account

try
    the variable z of type Number is 10 divided by 0
    print z
catch error
    print "Caught error: " + error
end try
"""

_UNIBOLD_CTRL_1 = """\
; Character-by-character Hello World (README example 1)
!s<30000>
$<0x#> $~'H' $<0x01> $#' $X $>
$<0x#> $~'e' $<0x01> $#' $X $>
$<0x#> $~'l' $<0x01> $#' $X $>
$<0x#> $~'l' $<0x01> $#' $X $>
$<0x#> $~'o' $<0x01> $#' $X $>
$<0x#> $~',' $<0x01> $#' $X $>
$<0x#> $~' ' $<0x01> $#' $X $>
$<0x#> $~'W' $<0x01> $#' $X $>
$<0x#> $~'o' $<0x01> $#' $X $>
$<0x#> $~'r' $<0x01> $#' $X $>
$<0x#> $~'l' $<0x01> $#' $X $>
$<0x#> $~'d' $<0x01> $#' $X $>
$<0x#> $~'!' $<0x01> $#' $X $N
$<0x00>
"""

_UNIBOLD_CTRL_2 = """\
; Heap memory, integer literals, pointer shifts, and numeric printing
!h<128>
$<0x#> $~65~ $>>>> $~105~
$<0x01> $"A=" $# $N
$<0x#> $~'Z' $<0x01> $#' $N
$<0x00>
"""

_UNIBOLD_CTRL_3 = """\
; Infinite loop with conditional check and break ($*br)
!s<64>
$<0x#> $~65~
![
  ?'A'[
    $<0x01> $"hit:" $#' $N
    $<0x#> $~66~
    $*con
  ]
  ?'B'[
    $<0x01> $"done:" $# $N
    $*br
  ]
]
$<0x00>
"""

_UNIBOLD_CTRL_4 = """\
; High-level string printing and exit directive
!h<256>
$<0x01> $"Welcome to UniBold!" $N
$<0x#> $~42~ $<0x01> $"ans=" $# $N
$<0x00>
$"unreachable" $N
"""

_FORS_CTRL_1 = """\
// String words, filter, pipe-for, and print (README example 1)
use std.lists
use std.strings

"the quick brown fox jumps over the lazy dog"
  >> strings.words
  >> lists.filter(fn(word) { word >> length > 3 })
  >> for word { "{word}: {word >> length}" }
  >> for line { line >> print }
"""

_FORS_CTRL_2 = """\
// Enums, match, pipe-map, sum, and test assertion (README example 2)
use std.lists

enum Shape { Circle(radius: int), Rect(width: int, height: int) }

fn area(shape: Shape): int {
  shape >> match {
    Circle(radius) { 3 * radius * radius }
    Rect(width, height) { width * height }
  }
}

[Circle(radius: 2), Rect(width: 3, height: 4)] >> lists.map(area) >> lists.sum -> total
"total area: {total}" >> print

test "a rectangle's area" {
  Rect(width: 3, height: 4) >> area >> assert_eq(12)
}
"""

_FORS_CTRL_3 = """\
// Mutability, while loop, conditionals, and string interpolation
mut acc = 0
mut i = 1
while i <= 5 {
  if i % 2 == 0 {
    acc = acc + i * 10
  } else {
    acc = acc + i
  }
  i = i + 1
}
"acc={acc}" >> print
"""

_FORS_CTRL_4 = """\
// Recursive function, closures, and lists.fold
use std.lists

fn fact(n: int): int {
  if n <= 1 { 1 } else { n * fact(n - 1) }
}

[1, 2, 3, 4]
  >> lists.map(fact)
  >> lists.fold(0, fn(a, b) { a + b })
  -> sum_fact
"sum_fact={sum_fact}" >> print
"""


SPECS = {
    'layman85054': (
        'layman',
        'Layman deterministic English programming language (the variable/of type/print/if-else if-else-end if/for each-end for/define function/define class/try-catch) / CPython WASI',
        'https://github.com/layman-lang/layman',
        [
            (_LAYMAN_CTRL_1, 'Hello, World!\nHello, Layman\n5\n10\n'),
            (_LAYMAN_CTRL_2, 'an error in the temperature reading\nfalse\n'),
            (_LAYMAN_CTRL_3, '[10, 20, 30]\n6\n'),
            (_LAYMAN_CTRL_4, '1050\nCaught error: Division by zero\n'),
        ],
        [
            'print missing_variable\n',
            'the variable x of type Number is "not a number"\n',
            'if 1 is 1 then\n  print "unclosed"\n',
        ],
    ),
    'unibold85054': (
        'Unibold-Language',
        'UniBold mode-switching tape esolang (!s/!h, $<0x#>/$<0x01>/$<0x02>/$<0x00>/$<0xF>, $~/$>/$X/$N/$#/$#", ![..], ?\'c\'[..]) / CPython WASI',
        'https://github.com/Colondry/Unibold-Language',
        [
            (_UNIBOLD_CTRL_1, 'Hello, World!\n'),
            (_UNIBOLD_CTRL_2, 'A=105\nZ\n'),
            (_UNIBOLD_CTRL_3, 'hit:A\ndone:66\n'),
            (_UNIBOLD_CTRL_4, 'Welcome to UniBold!\nans=42\n'),
        ],
        [
            '$<0x01> $"missing memory directive" $N\n',
            '!s<16> $<0x#> $"wrong mode for string" $<0x00>\n',
            '!s<16> $<0xF>\n',
        ],
    ),
    'fors85054': (
        'fors',
        'Fors statically-typed pipe-oriented language (use std.*, >> pipe, -> binding, mut, enum, fn/lambdas, match, for, test/assert_eq) / CPython WASI',
        'https://github.com/forslang/fors',
        [
            (_FORS_CTRL_1, 'quick: 5\nbrown: 5\njumps: 5\nover: 4\nlazy: 4\n'),
            (_FORS_CTRL_2, 'total area: 24\n'),
            (_FORS_CTRL_3, 'acc=69\n'),
            (_FORS_CTRL_4, 'sum_fact=33\n'),
        ],
        [
            'unknown_var >> print\n',
            '1 -> x\nx = 2\n',
            'test "bad" { 3 >> assert_eq(4) }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85054a.py', k], tests, ref)
