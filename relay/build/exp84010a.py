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


def _escape_c_double(s, esc_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif esc_dollar and c == '$':
            out.append('\\$')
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


def emit_carmen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = f'print("{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n'
    return _make_source(raw, text, 'carmen84010')


def emit_yesnt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('YesNt wrapper requires trailing LF')
    left, right = raw.split(D)
    need_escape = any(tok in left or tok in right for tok in ('${', '%in', '%out', '%read_line'))

    def esc_part(s):
        if not need_escape:
            return s
        return (
            s.replace('${', '${_dlr}{')
            .replace('%read_line', '${_pct}read_line')
            .replace('%out', '${_pct}out')
            .replace('%in', '${_pct}in')
        )

    safe_raw = esc_part(left) + D + esc_part(right)
    parts = []
    if need_escape:
        parts.append('global _dlr = $\n')
        parts.append('global _pct = %\n')
    for line in safe_raw[:-1].split('\n'):
        parts.append('print_line ' + line + '\n')
    return _make_source(raw, ''.join(parts), 'yesnt84010')


def emit_hafly(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Hafly wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = f'main = {{\n    printLn "{_escape_c_double(left, esc_dollar=True)}{D}{_escape_c_double(right, esc_dollar=True)}"\n}}\n'
    return _make_source(raw, text, 'hafly84010')


def emit_runeway(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = f'act main() {{\n    print("{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n}}\n'
    return _make_source(raw, text, 'runeway84010')


def emit_qu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Qu wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = f'fn main():\n  print("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, text, 'qu84010')


wrap = {
    'carmen84010': emit_carmen,
    'yesnt84010': emit_yesnt,
    'hafly84010': emit_hafly,
    'runeway84010': emit_runeway,
    'qu84010': emit_qu,
}

_YESNT_README = (
    'func greet:\n'
    '    var name = %in\n'
    '    print_line Hello, ${name}!\n'
    'end_func\n'
    '\n'
    'func add: a, b\n'
    '    return ${a} + ${b} calc\n'
    '\n'
    'call greet with Alice\n'
    'call greet with Bob\n'
    '\n'
    'call add with 3, 7\n'
    'var sum = %out\n'
    'print_line 3 + 7 = ${sum}\n'
)

_YESNT_FACT = (
    'global acc = 1\n'
    'var i = 1\n'
    'while ${i} <= 5:\n'
    '    global acc = ${acc} * ${i} calc\n'
    '    var i = ${i} + 1 calc\n'
    'end_while\n'
    'print_line fact5=${acc}\n'
)

_YESNT_GOTO = (
    'push_in world\n'
    'var msg = %in\n'
    'if 10 > 3:\n'
    '    goto ok\n'
    'else:\n'
    '    print_line fail\n'
    'end_if\n'
    'print_line skipped\n'
    'label ok\n'
    'print_line ok:${msg}\n'
)

_HAFLY_CALC = (
    'fact = \\n -> if(n == 0) 1\n'
    '    else n * fact (n - 1)\n'
    'f = \\x -> x + 2\n'
    'g = \\x -> x * 5\n'
    'h = g of f\n'
    'main = {\n'
    '    printLn (fact 5);\n'
    '    printLn (h 1);\n'
    '    printLn ((\\x -> x * x) $ (\\x -> x * x) 2.5);\n'
    '}\n'
)

_HAFLY_UFCS = (
    'squared = \\x -> x * x\n'
    'rec = [ name: "bob", age: 42 ]\n'
    'main = {\n'
    '    printLn 2.5.squared.squared;\n'
    '    printLn rec.name;\n'
    '    printLn rec.age;\n'
    '}\n'
)

_HAFLY_STATE = (
    'main = {\n'
    '    x <- var 10;\n'
    '    x := x + 32;\n'
    '    when (x == 42) {\n'
    '        printLn "The value of x is $x.";\n'
    '    };\n'
    '    case Ok {\n'
    '        Ok -> printLn "done";\n'
    '        Cancel -> printLn "cancel";\n'
    '    };\n'
    '}\n'
)

_RUNEWAY_FACT = (
    'act fact(n: int) -> int {\n'
    '    if n <= 1 {\n'
    '        1\n'
    '    } else {\n'
    '        n * fact(n - 1)\n'
    '    }\n'
    '}\n'
    'act main() {\n'
    '    if fact(5) == 120 {\n'
    '        println("120");\n'
    '    } else {\n'
    '        println("ERR");\n'
    '    }\n'
    '}\n'
)

_RUNEWAY_BITS = (
    'act main() {\n'
    '    let mut x: int = (1 << 4) | 5;\n'
    '    x = x ^ 3;\n'
    '    let arr: [int; 3] = [10, 20, x];\n'
    '    let pair: (int, bool) = (arr[2], arr[0] < arr[1]);\n'
    '    if pair[0] == 22 && pair[1] {\n'
    '        println("bit_ok");\n'
    '    } else {\n'
    '        println("bit_bad");\n'
    '    }\n'
    '}\n'
)

_RUNEWAY_TYPES = (
    "act classify(c: char, v: float) -> bool {\n"
    "    if c == 'A' && v > 1.5 {\n"
    '        true\n'
    "    } else if c == 'B' {\n"
    '        false\n'
    '    } else {\n'
    '        false\n'
    '    }\n'
    '}\n'
    'act main() {\n'
    "    if classify('A', 2.25) {\n"
    '        print("char_float_ok\\n");\n'
    '    }\n'
    '}\n'
)

_QU_POINT = (
    'import math.Add\n'
    'import math.length\n'
    'import math.sqrt\n'
    '\n'
    'class DebugInfo:\n'
    '  var data int = 7\n'
    '\n'
    'class Point2D:\n'
    '  impl Sync\n'
    '  impl Add:\n'
    '    fn add(other Point2D) Point2D:\n'
    '      return Point2D(x + other.x, y + other.y)\n'
    '  var debug_info = impl DebugInfo\n'
    '  var x int = 0\n'
    '  var y int = 0\n'
    '  fn init(x int, y int):\n'
    '    self.x = x\n'
    '    self.y = y\n'
    '  fn init():\n'
    '    x = 100\n'
    '    y = 100\n'
    '  fn length():\n'
    '    return sqrt(x * x + y * y)\n'
    '\n'
    'fn main():\n'
    '  var p1 = Point2D(100, 100)\n'
    '  var p2 Point2D = Point2D()\n'
    '  assert(p1.x == p2.x)\n'
    '  assert(p1.y == p2.y)\n'
    '  assert(p1.length() == length(p1))\n'
    '  assert(p1.data == p1.debug_info.data)\n'
    '  var p3 = Point2D(3, 4)\n'
    '  print(p3.length())\n'
)

_QU_VEC = (
    '#/ Multi-line\n'
    '   comment /#\n'
    'class Vec:\n'
    '  impl Add:\n'
    '    fn add(other Vec) Vec:\n'
    '      return Vec(x + other.x, y + other.y)\n'
    '  var x int = 0\n'
    '  var y int = 0\n'
    '  fn init(x int, y int):\n'
    '    self.x = x\n'
    '    self.y = y\n'
    '\n'
    'fn main():\n'
    '  var a = Vec(10, 20)\n'
    '  var b = Vec(3, 4)\n'
    '  var c = a + b\n'
    '  var i = 0\n'
    '  while i < 3:\n'
    '    i = i + 1\n'
    '  if c.x == 13 and i == 3:\n'
    '    print(c.x + c.y)\n'
    '  else:\n'
    '    print(0)\n'
)

_QU_FIB = (
    'fn fib(n int) int:\n'
    '  if n <= 1:\n'
    '    return n\n'
    '  return fib(n - 1) + fib(n - 2)\n'
    '\n'
    'fn tag(s str) str:\n'
    '  return s + "!"\n'
    '\n'
    'fn main():\n'
    '  print(tag("fib=" + str(fib(7))))\n'
)

SPECS = {
    'carmen84010': (
        'carmen-lang',
        'Music-composition language with pitches, pipelines, pitch-class sets, and scores / CPython WASI',
        'https://github.com/francescofarina/carmen-lang',
        [
            (
                'let theme = 1/8 [c4, d, e, f, g, a, b, c5];\ntheme |> transpose(2);',
                '[1/8 d4, 1/8 e4, 1/8 f#4, 1/8 g4, 1/8 a4, 1/8 b4, 1/8 c#5, 1/8 d5]\n',
            ),
            (
                'let chord = {0, 4, 7};\nprintln(chord |> prime_form());\nprintln(chord |> ic_vector());\nprintln(chord |> invert(2));',
                '[0, 3, 7]\n[0, 0, 1, 1, 1, 0]\n{2, 7, 10}\n',
            ),
            (
                'let add = fn(a, b) => a + b;\nlet nums = [1, 2, 3, 4];\nprintln(map(nums, fn(x) => add(x, x)));',
                '[2, 4, 6, 8]\n',
            ),
            (
                'score "Duo" {\n  @tempo 120;\n  timeline {\n    part "Piano" {\n      staff 0 {\n        [1/4 c5, 1/8 d5, 1/2 e5];\n      };\n    };\n  };\n};',
                'score "Duo"\n  @tempo 120\n  part "Piano"\n    staff 0: 1 items\n',
            ),
        ],
        [
            'let x = 1 / 0;\n',
            'let x = unknown_var + 1;\n',
            'print("unterminated\n',
        ],
    ),
    'yesnt84010': (
        'YesNt-Interpreter',
        'Line-based imperative language with func/call stacks, calc modifier, and ${var} interpolation / CPython WASI',
        'https://github.com/Stone-Red-Code/YesNt-Interpreter',
        [
            (_YESNT_README, 'Hello, Alice!\nHello, Bob!\n3 + 7 = 10\n'),
            (_YESNT_FACT, 'fact5=120\n'),
            (_YESNT_GOTO, 'ok:world\n'),
        ],
        [
            'print_line ${missing_var}\n',
            'unknown_cmd 123\n',
            'var x = %in\n',
        ],
    ),
    'hafly84010': (
        'hafly',
        'Haskell/Rust-flavored dynamic scripting language with UFCS, composition, and monadic refs / CPython WASI',
        'https://github.com/Sintrastes/hafly',
        [
            (_HAFLY_CALC, '120\n15\n39.0625\n'),
            (_HAFLY_UFCS, '39.0625\nbob\n42\n'),
            (_HAFLY_STATE, 'The value of x is 42.\ndone\n'),
        ],
        [
            'main = { printLn unknown_sym; }\n',
            'main = { x = 1; x := 2; }\n',
            'main = { printLn (1 / 0); }\n',
        ],
    ),
    'runeway84010': (
        'RuneWay',
        'Rust-inspired compiled language with act functions, typed bindings, bitwise ops, and Display str / CPython WASI',
        'https://github.com/Voiris/RuneWay',
        [
            (_RUNEWAY_FACT, '120\n'),
            (_RUNEWAY_BITS, 'bit_ok\n'),
            (_RUNEWAY_TYPES, 'char_float_ok\n'),
        ],
        [
            'act main() { println(42); }\n',
            'act main() { let x: int = 1; x = 2; }\n',
            'act main() { let x: int = true; }\n',
        ],
    ),
    'qu84010': (
        'qu-script',
        'Indentation-based OOP/trait scripting language with overloaded init, mixins, and UFCS / CPython WASI',
        'https://github.com/GsLogiMaker/qu-script',
        [
            (_QU_POINT, '5\n'),
            (_QU_VEC, '37\n'),
            (_QU_FIB, 'fib=13!\n'),
        ],
        [
            'fn main():\n  assert(1 == 2)\n',
            'fn main():\n  print(unknown_name)\n',
            'fn other():\n  print("no main")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84010a.py', k], tests, ref)
