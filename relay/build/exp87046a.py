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


def _escape_ow_str(s):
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


def emit_ow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ow-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main:\n'
        '  print: "' + _escape_ow_str(left) + D + _escape_ow_str(right) + '"\n'
    )
    return _make_source(raw, prog, 'ow87046')


wrap = {
    'ow87046': emit_ow,
}


# --- Positive controls & negative checks ---

_OW_CTRL_1 = """\
# OOP, inheritance, interface conformance, private field, enum, and to_string
enum Color:
  Red
  Green
  Blue

interface Named:
  fn label() -> string

class Greeter(Named):
  field private prefix
  field name

  fn new(p, n):
    set this.prefix: p
    set this.name: n

  fn label() -> string:
    return: this.prefix + " " + this.name

  fn to_string():
    return: this.label()

class LoudGreeter(Greeter):
  fn label() -> string:
    return: "LOUD " + this.name

main:
  set g: new Greeter("Hello,", "world!")
  set lg: new LoudGreeter("Hi", "OW")
  print: g
  print: lg.label()
  print: Color.Green
"""

_OW_CTRL_2 = """\
# YAML-style fn signatures, recursion, while, if/else if/else, and switch/case
fn fact(n: int):
  returns: int
  if n <= 1:
    return: 1
  return: n * fact(n - 1)

fn classify(x: int) -> string:
  switch x:
    case 1:
      return: "one"
    case 2, 3:
      return: "few"
    default:
      return: "many"

main:
  set i int: 1
  set acc int: 0
  while i <= 4:
    set acc: acc + i
    set i: i + 1
  if acc == 10 && fact(5) == 120:
    print: "sum=" + acc + " fact=" + fact(5)
  else if acc > 0:
    print: "other"
  else:
    print: "zero"
  print: classify(2) + "," + classify(9)
"""

_OW_CTRL_3 = """\
# Arrays, dictionaries, map_* builtins, json, and model save/find/delete
model Task:
  title string
  done bool
  priority int

main:
  set xs: array(3, 7)
  set xs[1]: 9
  print: "len=" + len(xs) + " mid=" + xs[1]

  set d: {"Magma Cube": "x", version: 6}
  call: map_set(d, "extra", 42)
  print: "has=" + map_has(d, "Magma Cube") + " sz=" + map_size(d) + " v=" + map_get(d, "missing", 0)

  save Task: {title: "Ship v1", done: true, priority: 1}
  save Task: {title: "Docs", done: false, priority: 2}
  set open: find Task where done == false
  print: "open=" + open[0].title + " id=" + open[0].id
  delete Task where done == true
  print: "left=" + len(find Task)
"""

_OW_CTRL_4 = """\
# Exceptions (try/catch/finally/throw), assert, and numeric/string builtins
fn safe_div(a: int, b: int) -> int:
  if b == 0:
    throw: "zero-div"
  return: a / b

main:
  set ok bool: false
  try:
    call: assert(true, "fine")
    set v int: safe_div(10, 0)
    print: v
  catch err:
    print: "caught=" + err
    set ok: true
  finally:
    print: "done=" + ok
  print: "mod=" + mod(17, 5) + " int=" + int("21") + " str=" + str(99)
"""


SPECS = {
    'ow87046': (
        'ow-lang',
        'Ow YAML-looking indentation-based OOP/imperative language (main:/fn/class/interface/enum/model/set/print/if/while/switch/try/catch/map_*) / CPython WASI',
        'https://github.com/OW-Programing-Language/ow-lang',
        [
            (_OW_CTRL_1, 'Hello, world!\nLOUD OW\nColor.Green\n'),
            (_OW_CTRL_2, 'sum=10 fact=120\nfew,many\n'),
            (_OW_CTRL_3, 'len=3 mid=9\nhas=true sz=3 v=0\nopen=Docs id=2\nleft=1\n'),
            (_OW_CTRL_4, 'caught=zero-div\ndone=true\nmod=2 int=21 str=99\n'),
        ],
        [
            'print: "missing main"\n',
            'main:\n  print: "unclosed\n',
            'interface Shape:\n  fn area() -> int\nclass Bad(Shape):\n  field x\nmain:\n  print: 1\n',
            'class Box:\n  field private secret\n  fn new(v):\n    set this.secret: v\nmain:\n  set b: new Box(5)\n  print: b.secret\n',
            'main:\n  set x int: "not_an_int"\n  print: x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87046a.py', k], tests, ref)
