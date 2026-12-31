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


def emit_lafun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lafun-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '\\fun{main}{}{\n  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'lafun92016')


def emit_mali(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MALI wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main {\n  write "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n}\n'
    return _make_source(raw, prog, 'mali92016')


wrap = {
    'lafun92016': emit_lafun,
    'mali92016': emit_mali,
}


_LAFUN_CTRL_1 = """\
\\section{Implementation}

\\fun{SqL2Norm2D}{v}{
  \\fun{Sq}{n}{ return n * n; }
  SqX := Sq(v.x);
  SqY := Sq(v.y);
  return SqX + SqY;
}

\\section{Usage}

\\class{Vector2}{x, y}{
  self.x = x;
  self.y = y;
}

\\fun{main}{}{
  vector := Vector2(3, 4);
  print("vector: x=" + vector.x + ", y=" + vector.y);
  print("SqL2Norm2D(vector):", SqL2Norm2D(vector));
}
"""

_LAFUN_CTRL_2 = """\
\\class{Vector2D}{x, y}{
  self.x = x;
  self.y = y;
}

\\fun{Vector2D::scale}{k}{
  self.x = self.x * k;
  self.y = self.y * k;
}

\\fun{Vector2D::add}{other}{
  self.x = self.x + other.x;
  self.y = self.y + other.y;
}

\\fun{Vector2D::toString}{}{
  return "Vector2D{" + self.x + ", " + self.y + "}";
}

\\fun{main}{}{
  vec := Vector2D(10, 20);
  vec.scale(0.5);
  vec.add(Vector2D(5, 5));
  print(vec.toString());
}
"""

_LAFUN_CTRL_3 = """\
\\fun{fact}{n}{
  if n <= 1 {
    return 1;
  } else {
    return n * fact(n - 1);
  }
}

\\fun{classify}{x}{
  if x < 0 {
    return "neg";
  } else if x == 0 {
    return "zero";
  } else {
    return "pos";
  }
}

\\fun{main}{}{
  print("fact(5)=" + fact(5));
  print("hex=" + 0xff);
  acc := 0;
  i := 1;
  while i <= 5 {
    acc = acc + i;
    i = i + 1;
  }
  print("sum=" + acc + ":" + classify(acc));
}
"""

_LAFUN_CTRL_4 = """\
\\class{Person}{name}{
  self.name = name;
}

\\fun{makeCounter}{start}{
  count := start;
  \\fun{inc}{}{
    count = count + 1;
    return count;
  }
  return inc;
}

\\fun{main}{}{
  c := makeCounter(10);
  print("c1=" + c());
  print("c2=" + c());
  p := Person("Bob");
  p.name = "Carol";
  print("name=" + p.name);
}
"""


_MALI_CTRL_1 = """\
# Inheritance, overriding, and constructor super calls
class Animal {
  init () {
  }
  public void print_diet() {
    write "Omnivore";
  }
}

class Lion extends Animal {
  init () {
  }
  public void print_diet() {
    write "Carnivore";
  }
}

class Cow extends Animal {
  init () {
  }
  public void print_diet() {
    write "Hervibore";
  }
}

class Rectangle {
  attr {
    private float height;
    private int width;
  }
  init (int h, int w) {
    height = h;
    width = w;
  }
  public float get_area() {
    return height * width;
  }
}

class Square extends Rectangle {
  init (int side) : Rectangle(side, side) {
  }
}

main {
  Animal a;
  Lion l;
  Cow c;
  a = Animal();
  l = Lion();
  c = Cow();
  a.print_diet();
  l.print_diet();
  c.print_diet();

  Square sq(5);
  int ar;
  ar = sq.get_area();
  write "area", ar;
}
"""

_MALI_CTRL_2 = """\
var {
  int cont;
  int a;
}

func int fact(int n) {
  if (n <= 1) {
    return 1;
  } else {
    return n * fact(n - 1);
  };
}

main {
  cont = 0;
  a = 2;
  write fact(5);
  if (a > 3) {
    write "More than 3";
  } elif (a > 1) {
    write "More than 1";
  } else {
    write "Small";
  };
  while (cont < 3) {
    write "Cycle";
    cont = cont + 1;
  };
}
"""

_MALI_CTRL_3 = """\
func void emit_char(char c) {
  write c;
}

main {
  int a;
  a = 1 + 1.5 + 'a' + true;
  write a;
  emit_char(65);
  if (1 and not ('\\0')) {
    write "truth-ok";
  };
  int grid[2][3];
  grid[1][2] = 14;
  write grid[1][2];
}
"""

_MALI_CTRL_4 = """\
main {
  int x, y;
  x = 2 + 3 * 4;
  y = (2 + 3) * 4;
  write x;
  write y;
  write 1, 1.5, 'a', true, "ok";
  if (not (true or false and false) and ((10 <> 5) and (2 <= 3))) {
    write "precedence-ok";
  };
}
"""


SPECS = {
    'lafun92016': (
        'lafun-language',
        'LaFuN + FuN literate LaTeX/JS-like language (\\fun/\\class definitions, :: methods, := decls, if/else if/else, while, return, print) / CPython WASI',
        'https://github.com/mortie/lafun-language',
        [
            (_LAFUN_CTRL_1, 'vector: x=3, y=4\nSqL2Norm2D(vector): 25\n'),
            (_LAFUN_CTRL_2, 'Vector2D{10, 15}\n'),
            (_LAFUN_CTRL_3, 'fact(5)=120\nhex=255\nsum=15:pos\n'),
            (_LAFUN_CTRL_4, 'c1=11\nc2=12\nname=Carol\n'),
        ],
        [
            '\\fun{main}{}{\n  undeclared = 5;\n}\n',
            '\\fun{helper}{x}{\n  return x;\n}\n',
            '\\fun{main}{}{\n  print("unclosed);\n}\n',
        ],
    ),
    'mali92016': (
        'MALI',
        'MALI imperative/OOP language (classes/extends/access control, global var{}, func, main{}, multidimensional arrays, logical arithmetic/casting, if/elif/else, while, write) / CPython WASI',
        'https://github.com/mauriciogm97/MALI',
        [
            (_MALI_CTRL_1, 'Omnivore\nCarnivore\nHervibore\narea 25\n'),
            (_MALI_CTRL_2, '120\nMore than 1\nCycle\nCycle\nCycle\n'),
            (_MALI_CTRL_3, '100\nA\ntruth-ok\n14\n'),
            (_MALI_CTRL_4, '14\n20\n1 1.5 a true ok\nprecedence-ok\n'),
        ],
        [
            'func int f() { return 1; }\n',
            'class Box { attr { private int secret; } init () { secret = 7; } }\nmain { Box b(); write b.secret; }\n',
            'main { write "unterminated; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92016a.py', k], tests, ref)
