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


def emit_ocfi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OCaml-Functional-Interpreter wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    out_cmds = []
    for ln in lines:
        if D in ln:
            a, b = ln.split(D)
            lit = _escape_c_double(a) + D + _escape_c_double(b)
        else:
            lit = _escape_c_double(ln)
        out_cmds.append('push "' + lit + '"')
        out_cmds.append('println')
    out_cmds.append('quit')
    prog = '\n'.join(out_cmds) + '\n'
    return _make_source(raw, prog, 'ocfi86037')


wrap = {
    'ocfi86037': emit_ocfi,
}


# --- Positive controls & negative checks ---

_OCFI_CTRL_1 = """\
;; README example + stack, arithmetic, sign, toString, swap
push 42
push "The answer is: "
cat
println
push 10
push 5
sub
push 3
mult
push 2
div
push -7
sign
add
toString
push "val="
cat
println
push 17
push 5
rem
println
quit
"""

_OCFI_CTRL_2 = """\
;; Boolean logic, comparisons, if, mixed int/float, and div-by-zero :error:
push :true:
push :false:
or
push :true:
and
not
println
push 1
push 2
push 5
push 10
lessThan
if
println
push 2.5
push 4
mult
push 10.0
equal
println
push 1
push 0
div
println
quit
"""

_OCFI_CTRL_3 = """\
;; Lexical scoping (let..end), closures, shadowing, and recursive factorial
let
  push 100
  push x
  assign
  pop

  fun addX param
    param
    x
    add
  funEnd

  let
    push 50
    push x
    assign
    pop
    addX
    push 5
    call
    println
  end
  pop

  fun fact n
    fun baseCase dummy
      push 1
    funEnd
    fun recCase dummy
      n
      fact
      n
      push 1
      sub
      call
      mult
    funEnd
    baseCase
    recCase
    n
    push 1
    equal
    if
    push :unit:
    call
  funEnd

  fact
  push 5
  call
  println
end
quit
"""

_OCFI_CTRL_4 = """\
;; In/out reference parameters (inOutFun) and swap
let
  push 10
  push x
  assign
  pop

  inOutFun increment n
    n
    push 1
    add
    push n
    assign
    pop
  funEnd

  x
  increment
  call
  pop

  x
  increment
  call
  pop

  push "next"
  x
  swap
  println
  println
end
quit
"""


SPECS = {
    'ocfi86037': (
        'OCaml-Functional-Interpreter',
        'Custom stack-based functional language (push/pop/swap/add..sign/and..lessThan/if/let..end/assign/fun..funEnd/inOutFun/call/cat/println/quit) / CPython WASI',
        'https://github.com/riley-anderson2/OCaml-Functional-Interpreter',
        [
            (_OCFI_CTRL_1, 'The answer is: 42\nval=6\n2\n'),
            (_OCFI_CTRL_2, ':false:\n1\n:true:\n:error:\n'),
            (_OCFI_CTRL_3, '105\n120\n'),
            (_OCFI_CTRL_4, 'next\n12\n'),
        ],
        [
            'push "unterminated\nquit\n',
            'fun f x\n  push 1\nquit\n',
            'println\nquit\n',
            'push 12abc\nquit\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86037a.py', k], tests, ref)
