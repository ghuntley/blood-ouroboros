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


def _emit_ved_raw_prints(s):
    if not s:
        return []
    stmts = []
    segs = s.split('"#')
    for idx, seg in enumerate(segs):
        if idx > 0:
            stmts.append('print "\\"#"')
        if seg:
            if seg.endswith('"'):
                head = seg[:-1]
                if head:
                    stmts.append('print #"' + head + '"#')
                stmts.append('print "\\""')
            else:
                stmts.append('print #"' + seg + '"#')
    return stmts


def emit_ved(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '"#' not in left and '"#' not in right and not right.endswith('"'):
        prog = 'print #"' + left + D + right + '"#\n'
        return _make_source(raw, prog, 'ved94004')

    left_parts = left.split('"#')
    right_parts = right.split('"#')
    stmts = []
    if len(left_parts) > 1:
        stmts.extend(_emit_ved_raw_prints('"#'.join(left_parts[:-1]) + '"#'))
    left_tail = left_parts[-1]
    right_head = right_parts[0]
    trailing_quote = False
    if len(right_parts) == 1 and right_head.endswith('"'):
        right_head = right_head[:-1]
        trailing_quote = True
    stmts.append('print #"' + left_tail + D + right_head + '"#')
    if trailing_quote:
        stmts.append('print "\\""')
    if len(right_parts) > 1:
        stmts.extend(_emit_ved_raw_prints('"#' + '"#'.join(right_parts[1:])))
    prog = '\n'.join(stmts) + '\n'
    return _make_source(raw, prog, 'ved94004')


wrap = {
    'ved94004': emit_ved,
}


_VED_CTRL_1 = """\
-- Functions, variables, interpolation, when, and each
think add needs a: num, b: num -> num
  give a + b

think greet needs name: text -> text
  give "Hello, {name}!"

let msg = greet("World")
println msg

mut let total = 0
each i in [1, 2, 3, 4, 5]
  when
    i > 3 => total = total + add(i, 10)
    i = 2 => total = total + 5
    otherwise => total = total + i

println "total={total}"
"""

_VED_CTRL_2 = """\
-- Shapes, default fields, with-update, and maybe/nothing
shape Point
  x: num
  y: num

shape User
  name: text
  age: num = 0

let p1 = Point { x: 10, y: 20 }
let p2 = p1 with { x: 99 }
let u = User { name: "Alice" }
let tag: maybe[text] = nothing

when
  tag is nothing => println "none"
  otherwise => println tag

let present: maybe[text] = "ok"
when
  present is not nothing => println "{u.name}:{u.age}:{p2.x},{p2.y}"
  otherwise => println "missing"
"""

_VED_CTRL_3 = """\
-- Result error handling: ok[T, E], fail, try propagation, and handlers
think divide needs a: dec, b: dec -> ok[dec, text]
  when
    b = 0 => fail "division by zero"
    otherwise => give a / b

think double_div needs a: dec, b: dec -> ok[dec, text]
  let q = try divide(a, b)
  give q * 2.0

let r1 = divide(10.0, 2.0)
  ok r => println "Result: {r}"
  fail e => println "Error: {e}"

let r2 = double_div(10.0, 0.0)
  ok r => println "Result: {r}"
  fail e => println "Error: {e}"
"""

_VED_CTRL_4 = """\
-- Pipe operator, arrow lambdas, raw strings, and stdlib
let piped = [1, 2, 3, 4, 5]
  |> keep(x => x > 2)
  |> each(x => x * 10)
  |> fold(0, (acc, x) => acc + x)

let raw = #"no {interpolation} here"#
let words_joined = ["ved", "lang"] |> join("-") |> upper()
println "{piped}|{words_joined}|{len(raw)}|{raw}"
"""


SPECS = {
    'ved94004': (
        'VeD-LaNg',
        'VED full-stack/systems language (2-space indent, -- comments, let/mut let, think/needs/give, shape+with, when/otherwise, each..in, ok/fail/try, maybe/nothing, |> pipes + => lambdas, #"..."# raw strings, print/println) / CPython WASI',
        'https://github.com/vornyx-rs/VeD-LaNg',
        [
            (_VED_CTRL_1, 'Hello, World!\ntotal=38\n'),
            (_VED_CTRL_2, 'none\nAlice:0:99,20\n'),
            (_VED_CTRL_3, 'Result: 5.0\nError: division by zero\n'),
            (_VED_CTRL_4, '120|VED-LANG|23|no {interpolation} here\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'think f needs a: num, b: num -> num\n  give a / b\nprintln f(10, 0)\n',
            'let x: num = "wrong"\nprintln x\n',
            'println undefined_ident\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp94004a.py', k], tests, ref)
