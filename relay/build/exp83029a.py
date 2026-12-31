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


def _split_xoomonk_chunks(s):
    chunks = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 and c != '"':
            buf.append(c)
        else:
            if buf:
                chunks.append(('str', ''.join(buf)))
                buf.clear()
            chunks.append(('char', o))
    if buf:
        chunks.append(('str', ''.join(buf)))
    return chunks


def emit_xoomonk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lchunks = _split_xoomonk_chunks(left)
    rchunks = _split_xoomonk_chunks(right)
    mid_prefix = ''
    if lchunks and lchunks[-1][0] == 'str':
        mid_prefix = lchunks.pop()[1]
    mid_suffix = ''
    if rchunks and rchunks[0][0] == 'str':
        mid_suffix = rchunks.pop(0)[1]

    parts = []
    for kind, val in lchunks:
        if kind == 'str':
            parts.append(f'print string "{val}";')
        else:
            parts.append(f'print char {val};')
    parts.append(f'print string "{mid_prefix}{D}{mid_suffix}";')
    for kind, val in rchunks:
        if kind == 'str':
            parts.append(f'print string "{val}";')
        else:
            parts.append(f'print char {val};')

    prog = ''.join(parts) + '\n'
    return _make_source(raw, prog, 'xoomonk83029')


wrap = {
    'xoomonk83029': emit_xoomonk,
}


# --- Positive controls & negative checks ---

_XOOMONK_CTRL_1 = """\
a := {
  c := 5
  d := c
}
b := a*
b.c := 17
print a
print b
k := 65
print char k
print string "val=";
print a.d;
print string "!"
r := 14
shadow := {
  r := 12
  print r
}
print r
"""

_XOOMONK_CTRL_2 = """\
$.r := 4
a := {
  print string "saturated"
  d := c
}
b := a*
print a
print b
a.c := 7
print a
print b
b.c := 5
print b
q := {
  print string "hello"
  c := $.r
  j := d
}
q.d := 5
print q.c
u := {
  b := 7
  d := c
}
u.b := 4
print u
u.c := 4
print u
"""

_XOOMONK_CTRL_3 = """\
perimeter := {
  o1 := $.mul*
  o1.x := x
  o1.y := 2
  o2 := $.mul*
  o2.x := y
  o2.y := 2
  o3 := $.add*
  o3.x := o1.result
  o3.y := o2.result
  result := o3.result
}
p1 := perimeter*
p1.x := 13
p1.y := 6
print p1.result
p2 := perimeter*
p2.x := 4
p2.y := 1
print p2.result
d1 := $.div*
d1.x := 29
d1.y := 4
print d1.result
g1 := $.gt*
g1.x := d1.result
g1.y := 6
c1 := $.if*
c1.then := {
  y := x
  print string "gt-true"
}
c1.else := {
  y := x
  print string "gt-false"
}
c1.cond := g1.result
n1 := $.not*
n1.x := g1.result
print n1.result
"""

_XOOMONK_CTRL_4 = """\
l := $.loop*
$.n := 5
$.acc := 1
l.do := {
  y := x
  m := $.mul*
  m.x := $.acc
  m.y := $.n
  $.acc := m.result
  s := $.sub*
  s.x := $.n
  s.y := 1
  $.n := s.result
  continue := s.result
}
print $.acc
$.a := 0
$.b := 1
$.steps := 7
f := $.loop*
f.do := {
  y := x
  nx := $.add*
  nx.x := $.a
  nx.y := $.b
  $.a := $.b
  $.b := nx.result
  st := $.sub*
  st.x := $.steps
  st.y := 1
  $.steps := st.result
  continue := st.result
}
print $.a
"""


SPECS = {
    'xoomonk83029': (
        'Xoomonk',
        'Xoomonk 1.0 imperative malingering-updatable-store language (:=, {...} blocks, * copy, $ global, $.add/sub/mul/div/gt/not/if/loop, print string/char/expr) / CPython WASI',
        'https://github.com/catseye/Xoomonk',
        [
            (_XOOMONK_CTRL_1, '[c=5,d=5]\n[c=17,d=5]\nA\nval=5!\n12\n14\n'),
            (_XOOMONK_CTRL_2, '[c=?,d=0]\n[c=?,d=0]\nsaturated\n[c=7,d=7]\n[c=?,d=0]\nsaturated\n[c=5,d=5]\nhello\n4\n[b=4,c=?,d=0]\n[b=7,c=4,d=4]\n'),
            (_XOOMONK_CTRL_3, '38\n10\n7\ngt-true\n0\n'),
            (_XOOMONK_CTRL_4, '120\n13\n'),
        ],
        [
            '$ := 4\n',
            'a := { b := 6 }\nprint a.c\n',
            'a := { d := c }\nx := a.c\n',
            'a := { b := b }\n',
            'print r\nr := 5\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83029a.py', k], tests, ref)
