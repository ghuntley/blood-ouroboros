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


def emit_punyforth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print: "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'punyforth88004')


wrap = {
    'punyforth88004': emit_punyforth,
}


# --- Positive controls & negative checks ---

_PF_CTRL_1 = """\
( Colon definitions, recursion, hyper-static binding, and override )
: square ( n -- n^2 ) dup * ;
: fact ( n -- n! )
  dup 1 <= if
    drop 1
  else
    dup 1- fact *
  then ;

println: "Hello world!"
4 square . cr
6 fact . cr

: greet print: 'foo' ;
: call-greet greet print: 'bar' ;
: greet print: 'baz' ;
call-greet cr

: greet override greet print: '!' ;
greet cr
"""

_PF_CTRL_2 = """\
\\ Variables, constants, do/+loop, nested-exit, and begin loops
variable: var1
54 init-variable: var2
42 constant: answer

var2 @ var1 !
var1 ? space answer . cr

: loop-demo ( -- )
  5 0 do i . loop cr
  10 0 do i . 2 +loop cr
  0 8 do i . -2 +loop cr ;
loop-demo

: nested-exit ( -- )
  5 0 do
    5 i 1+ do
      j i + 7 = if
        i . space j . cr
        unloop unloop
        exit
      then
    loop
  loop ;
nested-exit

: countdown-until ( n -- )
  begin
    dup .
    1- dup
  0 < until
  drop ;
5 countdown-until cr

: countdown-while ( n -- )
  begin
    dup 0 >=
  while
    dup . 1-
  repeat
  drop ;
5 countdown-while cr
"""

_PF_CTRL_3 = """\
\\ Quotations, Factor-style combinators, and create: does>
3 { 1+ 5 * } execute . cr
1 2 4 { + } dip . space . cr
1 2 4 { + } keep . space . space . cr
"john" ".doe" { 1+ c@ } { 2 + c@ } bi* = . cr
"john" ".doe" { strlen } bi@ = . cr

: array: ( size "name" -- ) ( index -- addr )
  create: cells allot
  does> swap cells + ;

10 array: numbers
12 3 numbers !
3 numbers @ . cr

: constant:
  create: ,
  does> @ ;

: struct 0 ;
: field:
  create: over , +
  does> @ + ;

struct
  cell field: .width
  cell field: .height
constant: Rect

: new-rect: ( "name" -- )
  Rect create: allot ;

: area ( rect -- area )
  dup .width @ swap .height @ * ;

new-rect: r1
3 r1 .width !
5 r1 .height !
r1 area . cr
"""

_PF_CTRL_4 = """\
\\ Case statements, exceptions, deferred words, hex:/char literals, and unit tests
exception: EZERODIV

: div ( q d -- r )
  dup 0= if
    EZERODIV throw
  else
    /
  then ;

: test-div ( q d -- r )
  ['] div catch
    case
      EZERODIV of
        println: '/ by zero'
        2drop 0
      endof
      throw
    endcase ;

20 4 test-div . cr
10 0 test-div . cr

defer: myword1
: myword2 myword1 print: 'bar' ;
: printfoo print: 'foo' ;
: printbaz print: 'baz' ;
' myword1 is: printfoo
myword2 cr
' myword1 is: printbaz
myword2 cr

hex: FF . space $A emit cr

: test:add 1 2 + 3 =assert ;
: test:sub 8 3 - 5 =assert ;
test
"""


SPECS = {
    'punyforth88004': (
        'punyforth',
        'Punyforth stack-based concatenative Forth-inspired language (: ;, create:/does>, { } quotations/combinators, if/case/do/begin loops, defer:/is:, exception:/catch/throw, test:) / CPython WASI',
        'https://github.com/zeroflag/punyforth',
        [
            (_PF_CTRL_1, 'Hello world!\n16\n720\nfoobar\nbaz!\n'),
            (_PF_CTRL_2, '54 42\n01234\n02468\n86420\n4 3\n543210\n543210\n'),
            (_PF_CTRL_3, '20\n4 3\n4 6 1\n-1\n-1\n12\n15\n'),
            (_PF_CTRL_4, '5\n/ by zero\n0\nfoobar\nbazbar\n255 A\n2 tests, 2 passed, 0 failed, 0 errors\nAll passed\n'),
        ],
        [
            'println: "unterminated\n',
            'nonexistent-word .\n',
            ': broken 1 2 +\n',
            '+ .\n',
            'exception: EFAIL\nEFAIL throw\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88004a.py', k], tests, ref)
