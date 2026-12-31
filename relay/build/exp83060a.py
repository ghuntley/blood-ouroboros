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


def _escape_vaq_double(s):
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


def emit_vaquero(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_vaq_double(left) + D + _escape_vaq_double(right) + '")\n'
    return _make_source(raw, prog, 'vaquero83060')


wrap = {
    'vaquero83060': emit_vaquero,
}


# --- Positive controls & negative checks ---

_VAQ_CTRL_1 = """\
; Delimited continuations (gate/capture), wall lexical isolation, and tail recursion
(def kres
  (gate
    (+ 1
      (capture kont
        (+ 7
          (kont (kont (kont 2))))))))

(def wres
  (let (x 10 y 25)
    (wall (z (+ x y))
      (* z 2))))

(proc fact-iter (n acc)
  (if (= n 0)
    acc
    (fact-iter (- n 1) (* acc n))))

(say "k=" kres ",w=" wres ",fact6=" (fact-iter 6 1))
"""

_VAQ_CTRL_2 = """\
; Restartable exceptions: guard, fail, error, and kontinue
(proc handler (err kontinue)
  (if (= err 'resume)
    (kontinue 69)
    (if (= err 'default)
      42
      (fail 'aww-hell))))

(proc show-it (e k)
  (list e.name e.form e.message))

(say
  (guard handler (+ 3 (fail 'default)))
  ":"
  (guard handler (+ 3 (fail 'resume)))
  ":"
  (guard show-it
    (error 'wrong-way '(go left) "Left was a poor choice.")))
"""

_VAQ_CTRL_3 = """\
; Procedural operators (macros) with quasiquotation, and reader literals
(op pentuple (x)
  %(list $x $x $x $x $x))

(def c #(cell 5))
(def v #(vector 2 3 5))
(def o #(object foo 2 bar 3))
(cell-set! c (+ c.val o.foo o.bar))

(say (pentuple 'ok))
(say "cell=" c.val ",vec=" v.length ":" v.1 ",obj=" (+ o.foo o.bar))
"""

_VAQ_CTRL_4 = """\
; Multiple dispatch with generic procedures (gen/spec), dotted pairs, and print
(gen describe (a b))
(spec describe ((a int) (b int)) (+ a b))
(spec describe ((a string) (b int)) (str a "*" b))
(spec describe ((a pair) (b symbol)) (list a.head a.tail b))

(print "sum=" (describe 14 28) "|")
(print "txt=" (describe "go" 3) "|")
(say "pair=" (describe '(1 . 2) 'end))
"""


SPECS = {
    'vaquero83060': (
        'Vaquero',
        'Lisp-1 scripting language (S-expressions/reader literals/dot-access/op macros/wall/gate+capture/guard+fail/gen+spec) / CPython WASI',
        'https://github.com/TurtleKitty/Vaquero',
        [
            (_VAQ_CTRL_1, 'k=12,w=70,fact6=720\n'),
            (_VAQ_CTRL_2, '42:72:(wrong-way (go left) "Left was a poor choice.")\n'),
            (_VAQ_CTRL_3, '(ok ok ok ok ok)\ncell=10,vec=3:3,obj=5\n'),
            (_VAQ_CTRL_4, 'sum=42|txt=go*3|pair=(1 2 end)\n'),
        ],
        [
            '(let (x 1 y 2) (wall (z (+ x y)) x))\n',
            '(def proc 42)\n',
            '(guard (proc (e k) (fail \'aww-hell)) (fail \'other))\n',
            '(say "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83060a.py', k], tests, ref)
