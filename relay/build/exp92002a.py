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


def _escape_sedna(s):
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
        elif c == '\0':
            out.append('\\0')
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\v':
            out.append('\\v')
        elif c == '\f':
            out.append('\\f')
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


def emit_sedna(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'lin main()\n  print("' + _escape_sedna(left) + D + _escape_sedna(right) + '")\nend\n'
    return _make_source(raw, prog, 'sedna92002')


wrap = {
    'sedna92002': emit_sedna,
}


_SEDNA_CTRL_1 = """\
enum SpringMonth = March | April | May | June
enum WeekDay attrs { String label } =
  Sun{ "Sunday" }
  | Mon{ "Monday" }
  | Tue{ "Tuesday" }

enum KeyEnum =
  KeyNull | KeySOH
  | KeySpace[32] | KeyExclam
  | KeyA[65] | KeyB

struct Box {
  Int x,
  Int y,
  Int width,
  Int height
}

fn rightEdge(Box b) Int
  return b.x + b.width
end

fn shift(Box b, Int dx)
  b.x = b.x + dx
end

lin main()
  var m = SpringMonth(2)
  var d = Tue
  if d is Tue then
    print(d.label + ":" + toString(m.i) + "\\n")
  elsif d isnt Sun then
    print("other\\n")
  end
  printInt(KeySpace.i)
  print(":")
  printInt(KeyB.i)
  print("\\n")

  var pair = ((10, 20, 30), true)
  var (inner, flag) = pair
  var (_, mid, _) = inner
  if flag then
    printInt(pair.1.3 + mid)
    print("\\n")
  end

  var bx = new Box{ x = 3, y = 4, width = 12, height = 5 }
  bx.shift(7)
  printInt(bx.rightEdge())
  print(":")
  print(toString(bx.oid != 0l) + "\\n")
end
"""

_SEDNA_CTRL_2 = """\
struct Vec2 {
  Int x,
  Int y
}

fn add(Vec2 a, Vec2 b) Vec2
  return new Vec2{ x = a.x + b.x, y = a.y + b.y }
end

fn factorial(Int n) Int
  if n <= 0 then
    return 1
  else
    return n * factorial(n - 1)
  end
end

lin main()
  printInt(factorial(5))
  print("\\n")

  var v1 = new Vec2{ x = 3, y = 7 }
  var v2 = new Vec2{ x = 5, y = -2 }
  var v3 = v1 + v2
  print(toString(v3.x) + "," + toString(v3.y) + "\\n")

  var mat = new 2d[3, 2][
    0, 1, 2,
    3, 4, 5
  ]
  printInt(mat[0, 1])
  print("\\n")

  var buf = new 1d(4)[.. 1]
  buf[2] = 9
  var sum = 0
  for x in buf do
    sum = sum + x
  end
  printInt(sum)
  print("\\n")

  for i < 2, j < 3 do
    print(toString(j) + toString(i) + " ")
  end
  print("\\n")
end
"""

_SEDNA_CTRL_3 = """\
union TileType = None | Solid(Int) | Water(Int, Float) | Lava

union WordTree =
  Leaf{ String word }
  | Branch{ String word, WordTree left, WordTree right }

fn joinTree(WordTree t) String
  if t is Leaf then
    return t.word
  else
    return t.word + "(" + joinTree(t.left) + "," + joinTree(t.right) + ")"
  end
end

lin main()
  var t = Water(7, 2.5)
  if t is Solid then
    print("solid\\n")
  elsif t is Water then
    var (depth, _) = t
    print(toString(t.t.i) + ":" + toString(depth) + ":" + toString(t.2) + "\\n")
  end

  if t.t is @Water then
    print("tag-ok\\n")
  end

  var tree = Branch{
    word = "root",
    left = Leaf{ word = "L" },
    right = Leaf{ word = "R" }
  }
  print(joinTree(tree) + "\\n")

  var opt = null[~TileType]
  if opt is null then
    print("empty\\n")
  end
end
"""

_SEDNA_CTRL_4 = """\
-- Numeric literals, strings, measure, bitwise, math, and gcCollect
lin main()
  var word = new String(new 1d['M', '4', 'R', 'I', '0'])
  print(word + ":" + toString(word[3]) + ":" + toString(|word|) + "\\n")

  var a = 15
  var b = 4
  print(toString(a / b) + ":" + toString(a /. b) + ":" + toString(2 ** 5) + "\\n")
  print(toString(|-42|) + ":" + toString((0x0F & 0x35) | (1 << 4)) + "\\n")
  print(toString(floor(3.9)) + ":" + toString(ceil(3.1)) + ":" + toString(toInt(sqrt(81.0))) + "\\n")
  gcCollect
  print("\\x4f\\x4b\\n")
end
"""


SPECS = {
    'sedna92002': (
        'sedna',
        'Sedna game-dev language (primitives/sized ints, enums w/ attrs, tuples, arrays/2d tensors, structs, tagged unions, nullables, operator overloading, for/while/if, lin/gcCollect, print) / CPython WASI',
        'https://github.com/dcco/sedna',
        [
            (_SEDNA_CTRL_1, 'Tuesday:2\n32:66\n50\n22:true\n'),
            (_SEDNA_CTRL_2, '120\n8,5\n3\n12\n00 01 10 11 20 21 \n'),
            (_SEDNA_CTRL_3, '2:7:2.5\ntag-ok\nroot(L,R)\nempty\n'),
            (_SEDNA_CTRL_4, 'M4RI0:I:5\n3:3.75:32\n42:21\n3:4:9\nOK\n'),
        ],
        [
            'fn main()\n  print("not linear\\n")\nend\n',
            'fn helper()\n  gcCollect\nend\nlin main()\n  helper()\nend\n',
            'enum Bad = A[10] | B[5]\nlin main()\n  printInt(A.i)\nend\n',
            'struct S { Int x }\nlin main()\n  var a = new S{ x = 1 }\n  var b = new S{ x = 1 }\n  print(toString(a = b))\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92002a.py', k], tests, ref)
