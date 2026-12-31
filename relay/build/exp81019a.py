D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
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


def emit_knox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('knox wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() void {\n'
        '    stl.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'knox81019')


def emit_custom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('custom-programming-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'custom81019')


def emit_venice(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'venice81019')


def emit_limp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('limp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'limp81019')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'knox81019': emit_knox,
    'custom81019': emit_custom,
    'venice81019': emit_venice,
    'limp81019': emit_limp,
}

# Knox positive controls
_KNOX_FIZZBUZZ = """\
func main() void {
    fizzbuzz(16);
}

func fizzbuzz(n : int) void {
    for i : int in stl.range(1, n, 1) {
        if i % 15 == 0 {
            stl.print("FizzBuzz");
        } else if i % 3 == 0 {
            stl.print("Fizz");
        } else if i % 5 == 0 {
            stl.print("Buzz");
        } else {
            stl.print(i);
        }
    }
}
"""

_KNOX_FIB = """\
func fib(n : int) int {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

func main() void {
    i : int = 0;
    sum : int = 0;
    while i < 8 {
        sum = sum + fib(i);
        i = i + 1;
    }
    stl.print(sum);
}
"""

_KNOX_ARITH = """\
func main() void {
    a : int = 7 * 6 - 20 / 4;
    ok : bool = (a == 37) && !(a < 0);
    stl.print(a);
    stl.print(ok);
}
"""

# custom-programming-language positive controls
_CUSTOM_ARITH = """\
# Arithmetic and variables
myname = string("Alex")
complex = int((2 + 3) * 4 - 6 / 2)
say(myname)
say(complex)
"""

_CUSTOM_REPEAT_IF = """\
x = int(0)
repeat 4 {
    x = int(x + 3)
    if x > 6 {
        say(x)
    }
}
if x == 12 {
    say("done")
}
"""

_CUSTOM_FUNC = """\
function greet {
    say("Hello from function!")
}
repeat 2 {
    call(greet)
}
"""

# Venice positive controls
_VENICE_JSON = """\
import map, join from "itertools"

enum Json {
  JsonObject(map<string: Json>),
  JsonArray(list<Json>),
  JsonString(string),
  JsonNumber(real),
  JsonBoolean(bool),
  JsonNull,
}

func serialize_json(j: Json) -> string {
  match j {
    case JsonObject(obj) {
      let it = ("\\(key): \\(serialize_json(value))" for key, value in obj);
      return "{" ++ join(it, ", ") ++ "}";
    }
    case JsonArray(values) {
      return "[" ++ join(map(values, serialize_json), ", ") ++ "]";
    }
    case JsonString(s) {
      return s.quoted();
    }
    case JsonNumber(x) {
      return string(x);
    }
    case JsonBoolean(x) {
      return string(x);
    }
    case JsonNull {
      return "null";
    }
  }
}

func main() -> void {
  let doc = JsonObject({
    "name": JsonString("venice"),
    "nums": JsonArray([JsonNumber(1), JsonNumber(2)]),
    "ok": JsonBoolean(true),
    "empty": JsonNull,
  });
  println(serialize_json(doc));
}
"""

_VENICE_REC = """\
func fact(n: int) -> int {
  if n <= 1 {
    return 1;
  }
  return n * fact(n - 1);
}

func main() -> void {
  let total = 0;
  for x in [3, 4, 5] {
    total = total + fact(x);
  }
  println("sum=\\(total)");
}
"""

_VENICE_ENUM = """\
enum Option {
  Some(int),
  None,
}

func unwrap_or(o: Option, d: int) -> int {
  match o {
    case Some(v) { return v; }
    case None { return d; }
  }
}

func main() -> void {
  let a = unwrap_or(Some(42), 0);
  let b = unwrap_or(None, 9);
  println("\\(a + b)");
}
"""

# Limp positive controls
_LIMP_IF = 'if {(= 256 (** 2 8)): "You know it."}\n'
_LIMP_MAP = '(map (n -> (+ n 1)) [1 2 3 4])\n'
_LIMP_FOLD = '(fold (acc x -> (+ acc (* x x))) 0 [1 2 3 4])\n'

SPECS = {
    'knox81019': (
        'knox',
        'Statically-typed Go-to-C systems language with func main, typed vars, and stl.print / CPython WASI',
        'https://github.com/AZHenley/knox',
        [
            (
                _KNOX_FIZZBUZZ,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (_KNOX_FIB, '33\n'),
            (_KNOX_ARITH, '37\ntrue\n'),
            (emit_knox('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'func main() void { x : int = 1 }\n',
            'func foo() void { stl.print("hi"); }\n',
            'func main() void { x : int; }\n',
            'func main() void { x : int = "oops"; }\n',
        ],
    ),
    'custom81019': (
        'custom-programming-language',
        'Imperative language with int/string vars, repeat, if, function/call, and say / CPython WASI',
        'https://github.com/jimmydin7/custom-programming-language',
        [
            (_CUSTOM_ARITH, 'Alex\n17\n'),
            (_CUSTOM_REPEAT_IF, '9\n12\ndone\n'),
            (_CUSTOM_FUNC, 'Hello from function!\nHello from function!\n'),
            (emit_custom('a"b\\c\n#x\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\n#x\nZ\n'),
        ],
        [
            'say(undefined_var)\n',
            'call(missing_fn)\n',
            'say("unterminated)\n',
            'x = int("not_an_int")\n',
        ],
    ),
    'venice81019': (
        'venice',
        'Statically-typed functional-imperative language with enum, match, interpolation, and ++ / CPython WASI',
        'https://github.com/iafisher/venice',
        [
            (_VENICE_JSON, '{name: "venice", nums: [1, 2], ok: true, empty: null}\n'),
            (_VENICE_REC, 'sum=150\n'),
            (_VENICE_ENUM, '51\n'),
            (emit_venice('a"b\\(x)\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\(x)\nZ\n'),
        ],
        [
            'func main() -> void { let x = 1 }\n',
            'func main() -> void { println(missing); }\n',
            'enum E { A } func main() -> void { match B { case A { println("ok"); } } }\n',
            'func main() -> void { println("unterminated); }\n',
        ],
    ),
    'limp81019': (
        'limp',
        'Functional S-expression language with if {cond: expr}, lambdas, lists, and map / CPython WASI',
        'https://github.com/byxor/limp',
        [
            (_LIMP_IF, 'You know it.\n'),
            (_LIMP_MAP, '[2 3 4 5]\n'),
            (_LIMP_FOLD, '30\n'),
            (emit_limp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '(+ 1 2\n',
            '(/ 10 0)\n',
            '(unknown_fn 1 2)\n',
            'if {true "no_colon"}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81019a.py', k], tests, ref)
