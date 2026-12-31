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


def _esc_str(s, quote='"', esc_bang_brace=False):
    out = []
    n = len(s)
    for i, ch in enumerate(s):
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == quote:
            out.append('\\' + quote)
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\0':
            out.append('\\0')
        elif esc_bang_brace and ch == '!' and i + 1 < n and s[i + 1] == '{':
            out.append('\\!')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_geko(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('geko wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = f'putln("{_esc_str(left)}{D}{_esc_str(right)}");\n'
    return _make_source(raw, text, 'geko81026')


def emit_dazzle(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Dazzle wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = (
        'fn main() {\n'
        f'    println!("{{}}", "{_esc_str(left)}{D}{_esc_str(right)}")\n'
        '}\n'
    )
    return _make_source(raw, text, 'dazzle81026')


def emit_czechtina(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = (
        'main {\n'
        f'    print "{_esc_str(left)}{D}{_esc_str(right)}";\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, text, 'czechtina81026')


def emit_lunex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lunex wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = (
        'val io = @import("std.io")\n'
        'fn main() {\n'
        f'  io.log("{_esc_str(left, esc_bang_brace=True)}{D}{_esc_str(right, esc_bang_brace=True)}")\n'
        '}\n'
    )
    return _make_source(raw, text, 'lunex81026')


def emit_iox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('iox wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _esc_str(left, quote="'")
    er = _esc_str(right, quote="'")
    text = f"'{el}{D}{er}' out\n"
    return _make_source(raw, text, 'iox81026')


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
    'geko81026': emit_geko,
    'dazzle81026': emit_dazzle,
    'czechtina81026': emit_czechtina,
    'lunex81026': emit_lunex,
    'iox81026': emit_iox,
}


# ============================================================================
# Positive controls & negative tests
# ============================================================================

_GEKO_CLASS = """class Sandwich {
  fun init(self, cheese, tomatoes) {
    self.cheese := cheese
    self.tomatoes := tomatoes
  }

  fun cook(self) {
    putln(
      "Sandwich is ready with "
      + str_of(self.cheese) + " cheese, "
      + str_of(self.tomatoes) + " tomatoes."
    )
  }
}

sandwich := Sandwich(3, 2)
sandwich.cook()
"""

_GEKO_FIB = """fun fib(n) {
  if n <= 1 {
    return n
  }
  return fib(n - 1) + fib(n - 2)
}
acc := 0
for x in [3, 4, 5, 6] {
  acc += fib(x)
}
putln("sum=", str_of(acc))
"""

_GEKO_LIST = """greetings := ["Nice to meet you", "Welcome aboard", "Hey"]
putln(greetings.choice() + ", " + "Geko", "!")
putln("len=" + str_of(greetings.len()))
"""

_DAZZLE_STRUCT_REF = """struct Order {
    pub number: i32
    pub total_cents: i32
}

fn main() {
    let mut orders = List<Order>()
    orders.push(Order{ number: 17, total_cents: 2000 })
    let number = &orders[0].number
    orders[0].total_cents += 500
    println!("Order {}: {} cents", number, orders[0].total_cents)
}
"""

_DAZZLE_ERR_OR = """fn half(n: i32) !-> i32 {
    if n % 2 != 0 {
        return error("{} is odd", n)
    }
    return n / 2
}

fn quarter(n: i32) !-> i32 {
    let h = half(n) or return
    return half(h) or return
}

fn main() {
    let a = quarter(8) or 0
    let b = quarter(6) or { e ->
        println!("failed: {}", e.message)
        -1
    }
    println!("{} {}", a, b)
}
"""

_DAZZLE_UNION_LOOP = """union Shape {
    Circle { r: i32 }
    Rect { w: i32, h: i32 }
    Empty {}
}

fn area(s: &Shape) -> i32 {
    switch s {
        case Circle(&c) { return 3 * c.r * c.r }
        case Rect(&r) { return r.w * r.h }
        case Empty { return 0 }
    }
}

fn main() {
    let mut xs = List<i32>()
    for i in 1..5 {
        xs.push(i)
    }
    let mut total = 0
    for &x in xs {
        total += x
    }
    let s = Rect{ w: 4, h: 5 }
    println!("area={} sum={}", area(&s), total)
}
"""

_CZ_PTR_LOOP = """zpracuj histo:pointer<int>, c:int, minimum:int { void
    for i:int -> 0 do 5 {
        if c == i + minimum {
            histo[i] += 1;
            return;
        }
    }
    histo[4] = histo[4] + 1;
}

main {
    histo:pointer<int> = [0, 0, 0, 0, 0];
    zpracuj histo, 12, 10;
    zpracuj histo, 10, 10;
    zpracuj histo, 99, 10;
    printf "%d,%d,%d\\n", histo[0], histo[2], histo[4];
    return 0;
}
"""

_CZ_CHAIN_ADDR = """inc p:pointer<int>, delta:int { void
    hodnota p += delta;
}

main {
    t:char = 'x';
    x:int = 10;
    inc adresa x, 32;
    if 'v' != t != 'h' -> println "ok:", x, ":", typeof x;
    else -> println "bad";
    return 0;
}
"""

_CZ_FOR_AZ = """double n:int { int
    return n * 2;
}

main {
    sum:int = 0;
    for i:int -> 1 az 4 -> sum += double i;
    println "sum=", sum;
    return 0;
}
"""

_LUNEX_DESTR = """val io = @import("std.io")

fn Animal(name, sound) {
  val self = struct {
    name = name
    sound = sound
    fn speak() {
      "!{name} says !{sound}"
    }
  }
  self
}

fn main() {
  val user = struct {
    name = "Alice"
    role = "admin"
    team = "runtime"
  }
  val { name, role: access, missing = "guest", ...extra } = user
  val [first, ...rest] = [10, 20, 30]
  val cat = Animal("Cat", "Meow")
  io.log(name, access, missing, first, rest.length, cat.speak())
}
"""

_LUNEX_FLOW = """val io = @import("std.io")

fn classify(n) {
  if n < 0 {
    "neg"
  } else if n == 0 {
    "zero"
  } else {
    "pos"
  }
}

fn check(x) {
  guard x != null else {
    io.log("guard_hit")
  }
  io.log("ok", x)
}

fn main() {
  val nums = [3, 1, 4, 1, 5]
  val doubled = nums.filter(fn(x) { x > 2 }).map(fn(x) { x * 2 })
  val total = doubled.reduce(fn(acc, x) { acc + x }, 0)
  val lbl = match classify(1) {
    "pos" => "positive"
    _ => "other"
  }
  check(null)
  check(total)
  io.log(lbl, "lunex".toUpper())
}
"""

_LUNEX_WATCH_DEFER = """val io = @import("std.io")

fn run_step() {
  defer { io.log("deferred") }
  var c = 1
  watch c {
    io.log("changed:" + str(c))
  }
  c = 10
  c = 20
}

fn main() {
  run_step()
}
"""

_IOX_SCOPE_ASSERT = """1,2
    + $sum
    _ - $diff
    (_),(1,2) == assert
    $sum,',',$diff out
"""

_IOX_FUNC_BRANCH = """message:
    "Hello there, ", _

"Ada" message out
'nonempty' $s
$s ?
    'yes' out
else
    'no' out
"""

_IOX_PIPE_MATH = """0 int $x
$x,10,20,12 + $total
$total out
1,2 type out
"""


SPECS = {
    'geko81026': (
        'geko',
        'Lightweight scripting language with classes, fun, := bindings, lists, and putln / CPython WASI',
        'https://github.com/geko-rs/geko',
        [
            (_GEKO_CLASS, 'Sandwich is ready with 3 cheese, 2 tomatoes.\n'),
            (_GEKO_FIB, 'sum=18\n'),
            (_GEKO_LIST, 'Nice to meet you, Geko!\nlen=3\n'),
            (emit_geko('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '',
            'putln("unclosed\n',
            'x = 42\nputln(str_of(x))\n',
            'putln(str_of(1 / 0))\n',
        ],
    ),
    'dazzle81026': (
        'Dazzle',
        'Memory-safe systems language with regions/references, !->/or error handling, unions, and println! / CPython WASI',
        'https://github.com/dazzle-lang/Dazzle',
        [
            (_DAZZLE_STRUCT_REF, 'Order 17: 2500 cents\n'),
            (_DAZZLE_ERR_OR, 'failed: 3 is odd\n2 -1\n'),
            (_DAZZLE_UNION_LOOP, 'area=20 sum=10\n'),
            (emit_dazzle('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '',
            'fn helper() { println!("no main") }\n',
            'fn main() { println!("{}") }\n',
            'union U { A {} B {} }\nfn main() { let u = A\nswitch u { case A {} } }\n',
        ],
    ),
    'czechtina81026': (
        'czechtina',
        'Czech-keyword C-inspired language with typed decls, pointers, for..do/az, and print/println / CPython WASI',
        'https://github.com/Ten-James/czechtina',
        [
            (_CZ_PTR_LOOP, '1,1,1\n'),
            (_CZ_CHAIN_ADDR, 'ok:42:int\n'),
            (_CZ_FOR_AZ, 'sum=20\n'),
            (emit_czechtina('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '',
            'helper { void println "no main"; }\n',
            'main { throw "boom"; return 0; }\n',
            'main { x:int = 1 / 0; return 0; }\n',
        ],
    ),
    'lunex81026': (
        'lunex-language',
        'Statically scoped backend scripting language with val/var, destructuring, guard/match/watch, and io.log / CPython WASI',
        'https://github.com/Megamexlevi2/lunex-language',
        [
            (_LUNEX_DESTR, 'Alice admin guest 10 2 Cat says Meow\n'),
            (_LUNEX_FLOW, 'guard_hit\nok 24\npositive LUNEX\n'),
            (_LUNEX_WATCH_DEFER, 'changed:10\nchanged:20\ndeferred\n'),
            (emit_lunex('a"b\\c\nd!{x}\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd!{x}\nZ\n'),
        ],
        [
            '',
            'val io = @import("std.io")\nio.log("no main")\n',
            'fn main() {\n  val x = 1\n  x = 2\n}\n',
            'fn main() {\n  val x = "unclosed\n}\n',
        ],
    ),
    'iox81026': (
        'iox',
        'Flow-based postfix pipe language with comma tuples, $var, _ insertion, ?/else, and out / CPython WASI',
        'https://github.com/flipcoder/iox',
        [
            (_IOX_SCOPE_ASSERT, '3,-1\n'),
            (_IOX_FUNC_BRANCH, 'Hello there, Ada\nyes\n'),
            (_IOX_PIPE_MATH, '42\nint,int\n'),
            (emit_iox("a'b\"c\\d\ne\n__INSERT_TABLE__\n").replace(D, 'Z'), "a'b\"c\\d\ne\nZ\n"),
        ],
        [
            '',
            '(1,2),(3,4) == assert\n',
            '$undefined out\n',
            "'unclosed out\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81026a.py', k], tests, ref)
