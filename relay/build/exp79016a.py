D = '__INSERT_TABLE__'

class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_c_dq(s, escape_hash=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif escape_hash and c == '#': out.append('\\#')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit_hlang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n') and D in raw[:-1]:
        left, right = raw[:-1].split(D)
        fn = 'puts'
    else:
        left, right = raw.split(D)
        fn = 'print'
    prog = (
        'def main() -> I32\n'
        f'  {fn}("{_escape_c_dq(left, escape_hash=True)}{D}{_escape_c_dq(right, escape_hash=True)}")\n'
        '  0\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_uwu(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'UwU?\nnuzzels "{_escape_c_dq(left)}{D}{_escape_c_dq(right)}"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_hoshi(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n') and D in raw[:-1]:
        left, right = raw[:-1].split(D)
        fn = 'io.println'
    else:
        left, right = raw.split(D)
        fn = 'io.print'
    prog = (
        'use io "std/io"\n\n'
        'func main() : int {\n'
        f'  {fn}("{_escape_c_dq(left)}{D}{_escape_c_dq(right)}")\n'
        '  return 0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_mshell(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n') and D in raw[:-1]:
        left, right = raw[:-1].split(D)
        cmd = 'wl'
    else:
        left, right = raw.split(D)
        cmd = 'w'
    prog = f'"{_escape_c_dq(left)}{D}{_escape_c_dq(right)}" {cmd}\n'
    res = Source(prog)
    res.raw = raw
    return res


def _emit_bffh_text(s):
    cmds = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                cmds.append('string "' + ''.join(buf) + '"')
                buf = []
            cmds.append(f'set {o} and right 1')
    if buf:
        cmds.append('string "' + ''.join(buf) + '"')
    return cmds


def emit_bffh(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = ['zero and right 1'] + _emit_bffh_text(left) + [f'string "{D}"'] + _emit_bffh_text(right) + ['zero']
    prog = (
        ' and '.join(parts) + '.\n'
        'left 1 and loop (left 1) and right 1.\n'
        'write.\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'hlang79016': ['h-lang', 'H hybrid systems/high-level language (struct, operator def +, String?, ??, for ..=, string interpolation, puts) / QuickJS WASI'],
    'uwu79016': ['UwU-lang', 'UwU-lang esoteric imperative language (UwU header, iws, nuzzels, OwO *notices ...* stawp, pwus/gweatew than) / QuickJS WASI'],
    'hoshi79016': ['hoshi-lang', 'hoshi-lang statically-typed OOP/functional language (interface/struct/impl, closures, structured bindings, io.println) / QuickJS WASI'],
    'mshell79016': ['mshell', 'mshell experimental concatenative shell-like stack language (quotations, lists, split/in/filter/each/:N:, wl/uw) / QuickJS WASI'],
    'bffh79016': ['Brainfuck for humans', 'Brainfuck for humans enumerated-motion & string-macro tape esolang (right/left N, loop, set, string, remark, write) / QuickJS WASI'],
}

wrap = {
    'hlang79016': emit_hlang,
    'uwu79016': emit_uwu,
    'hoshi79016': emit_hoshi,
    'mshell79016': emit_mshell,
    'bffh79016': emit_bffh,
}

tests = {
    'hlang79016': [
        (
            'struct Vec2\n'
            '  x: F64\n'
            '  y: F64\n\n'
            '  @[nogc]\n'
            '  def +(other: Vec2) -> Vec2\n'
            '    Vec2.new(@x + other.x, @y + other.y)\n'
            '  end\n\n'
            '  @[nogc]\n'
            '  def length_sq() -> F64\n'
            '    @x * @x + @y * @y\n'
            '  end\n'
            'end\n\n'
            'def find_label(id: I32) -> String?\n'
            '  if id == 1\n'
            '    return "player"\n'
            '  end\n'
            '  nil\n'
            'end\n\n'
            'def main() -> I32\n'
            '  pos = Vec2.new(3.0, 4.0) + Vec2.new(1.0, -1.0)\n'
            '  label = find_label(1) ?? "unknown"\n'
            '  total = 0\n'
            '  for i in 1..=5\n'
            '    total += i\n'
            '  end\n'
            '  puts("#{label}: pos=(#{pos.x}, #{pos.y}) len2=#{pos.length_sq} sum=#{total}")\n'
            '  0\n'
            'end\n',
            'player: pos=(4, 3) len2=25 sum=15\n',
        ),
        (
            'def classify(n: I32) -> String?\n'
            '  if n < 0\n'
            '    return "neg"\n'
            '  elsif n == 0\n'
            '    return nil\n'
            '  else\n'
            '    return "pos"\n'
            '  end\n'
            'end\n\n'
            'def main() -> I32\n'
            '  a = classify(-3) ?? "zero"\n'
            '  b = classify(0) ?? "zero"\n'
            '  c = classify(7) ?? "zero"\n'
            '  puts("#{a}/#{b}/#{c}")\n'
            '  0\n'
            'end\n',
            'neg/zero/pos\n',
        ),
        (
            'def fact(n: I32) -> I32\n'
            '  if n <= 1\n'
            '    return 1\n'
            '  end\n'
            '  n * fact(n - 1)\n'
            'end\n\n'
            'def main() -> I32\n'
            '  acc = 0\n'
            '  for k in 1..5\n'
            '    acc += fact(k)\n'
            '  end\n'
            '  print("factsum=#{acc}")\n'
            '  0\n'
            'end\n',
            'factsum=33',
        ),
    ],
    'uwu79016': [
        (
            'UwU?\n'
            'nuzzels "Hewwo World"\n',
            'Hewwo World',
        ),
        (
            'UwU is this fibonacci?\n\n'
            'a iws 1\n'
            'b iws 1\n'
            'c iws 0\n\n'
            'OwO *notices 100 gweatew than a *\n'
            '    c iws b\n'
            '    b iws b pwus a\n'
            '    a iws c\n'
            '    n iws n pwus 1\n'
            'stawp\n\n'
            'nuzzels a\n',
            '144',
        ),
        (
            'UwU factorial loop\n'
            'k iws 1\n'
            'res iws 1\n'
            'OwO *notices 6 gweatew than k *\n'
            '    res iws res tiwmes k\n'
            '    k iws k pwus 1\n'
            'stawp\n'
            'nuzzels "5!=" pwus res pwus "\\n"\n',
            '5!=120\n',
        ),
    ],
    'hoshi79016': [
        (
            'use lang "builtin"\n'
            'use io "std/io"\n\n'
            'interface Greeter {\n'
            '  say() : none\n'
            '}\n\n'
            'struct Person {\n'
            '  name: string,\n'
            '  constructor(name: string),\n'
            '}\n\n'
            'impl Person {\n'
            '  constructor(name: string) {\n'
            '    this.name = name\n'
            '  }\n'
            '}\n\n'
            'impl Person : Greeter {\n'
            '  say() : none {\n'
            '    io.println("Hello, " + this.name)\n'
            '  }\n'
            '}\n\n'
            'func main() : int {\n'
            '  let p = Person("world")\n'
            '  let greeter = Greeter(p)\n'
            '  greeter.say()\n'
            '  return 0\n'
            '}\n',
            'Hello, world\n',
        ),
        (
            'use io "std/io"\n\n'
            'func test_lambda(x: int, y: int, f: func (int, int) : int) : int {\n'
            '  return f(x, y)\n'
            '}\n\n'
            'func main() : int {\n'
            '  let salt = 100\n'
            '  let closure = func[salt] (x: int, y: int) : int {\n'
            '    return x + y + this.salt\n'
            '  }\n'
            '  let result = test_lambda(20, 3, closure)\n'
            '  io.println("res=" + result)\n'
            '  return 0\n'
            '}\n',
            'res=123\n',
        ),
        (
            'use io "std/io"\n\n'
            'struct Point {\n'
            '  x: int,\n'
            '  y: int,\n'
            '}\n\n'
            'func main() : int {\n'
            '  let [x, y] = Point(4, 9)\n'
            '  let [a, b, c] = int[3](10, 20, 30)\n'
            '  io.print(x + y + a + b + c)\n'
            '  return 0\n'
            '}\n',
            '73',
        ),
    ],
    'mshell79016': [
        (
            '"alpha;10\\nbeta;20\\ngamma;30\\n" lines (";" split :1: wl) each\n',
            '10\n20\n30\n',
        ),
        (
            '["keep me" "skip" "keep two" "nope"] ("keep" in) filter uw\n',
            'keep me\nkeep two\n',
        ),
        (
            '[1 2 3 4 5] (dup *) map len str w\n',
            '5',
        ),
    ],
    'bffh79016': [
        (
            'remark [Hello World from Brainfuck for humans].\n'
            'zero and right 1.\n'
            'string "Hello World!" and add 10.\n'
            'right 1 zero.\n'
            'left 1 and loop (left 1) and right 1.\n'
            'write.\n',
            'Hello World!\n',
        ),
        (
            'set \'A\' and output.\n'
            'add 2 and output.\n'
            'subtract 1 and output.\n'
            'set 10 and output.\n',
            'ACB\n',
        ),
        (
            'set 3 and right 1 and set 4 and left 1.\n'
            'loop (subtract 1 and right 1 and add 1 and left 1).\n'
            'right 1 and add 48 and output.\n',
            '7',
        ),
    ],
}

bad = {
    'hlang79016': 'def main() -> I32\n  puts(undefined_symbol)\n  0\nend\n',
    'uwu79016': 'UwU broken\na iws 1\nOwO *notices a gweatew than 0 *\n  a iws a minuws 1\n',
    'hoshi79016': 'use io "std/io"\nfunc main() : int {\n  io.println(missing_var)\n  return 0\n}\n',
    'mshell79016': '[1 2 3\n',
    'bffh79016': 'set 3 and loop (subtract 1.\n',
}


def register(reg):
    reg(
        'hlang79016',
        'qjs',
        ['--std', '--script', '/tools/exp79016a_hlang79016.js'],
        tests['hlang79016'],
        'github.com/hlangdev/h-lang',
    )
    reg(
        'uwu79016',
        'qjs',
        ['--std', '--script', '/tools/exp79016a_uwu79016.js'],
        tests['uwu79016'],
        'github.com/Deltaphish/UwU-lang',
    )
    reg(
        'hoshi79016',
        'qjs',
        ['--std', '--script', '/tools/exp79016a_hoshi79016.js'],
        tests['hoshi79016'],
        'github.com/XtherDevTeam/hoshi-lang',
    )
    reg(
        'mshell79016',
        'qjs',
        ['--std', '--script', '/tools/exp79016a_mshell79016.js'],
        tests['mshell79016'],
        'github.com/mitchpaulus/mshell',
    )
    reg(
        'bffh79016',
        'qjs',
        ['--std', '--script', '/tools/exp79016a_bffh79016.js'],
        tests['bffh79016'],
        'esolangs.org/wiki/Brainfuck_for_humans',
    )
