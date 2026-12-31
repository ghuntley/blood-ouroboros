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


def _escape_braced_double(s):
    return _escape_c_double(s).replace('{', '\\{').replace('}', '\\}')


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


def emit_rey(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rey wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main(): void {\n'
        '    println("' + _escape_braced_double(left) + D + _escape_braced_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rey82061')


def emit_skein(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '  print("' + _escape_braced_double(left) + D + _escape_braced_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'skein82061')


def emit_riu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'riu82061')


def emit_jajaja(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\r' in raw:
        raise ValueError('JAJAJA wrapper normalizes CRLF and cannot emit bare CR')
    left, right = raw.split(D)
    left_lines = left.split('\n')
    right_lines = right.split('\n')

    rules = []
    tokens = []
    idx = 0

    def add_rule(payload):
        nonlocal idx
        tok = f'R{idx}_'
        idx += 1
        rules.append(f'{tok}::=~{payload}')
        tokens.append(tok)

    for line in left_lines[:-1]:
        if line:
            add_rule(line)
        add_rule('')

    mid_line = left_lines[-1] + D + right_lines[0]
    if mid_line:
        add_rule(mid_line)

    for line in right_lines[1:]:
        add_rule('')
        if line:
            add_rule(line)

    prog = '\n'.join(rules) + '\n::=\n' + ''.join(tokens) + '\n'
    return _make_source(raw, prog, 'jajaja82061')


def emit_hulk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HULK wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'hulk82061')


def emit_toylang1(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Toylang1 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '};\n'
    )
    return _make_source(raw, prog, 'toylangone82061')


wrap = {
    'rey82061': emit_rey,
    'skein82061': emit_skein,
    'riu82061': emit_riu,
    'jajaja82061': emit_jajaja,
    'hulk82061': emit_hulk,
    'toylangone82061': emit_toylang1,
}


# --- Positive controls & negative checks ---

_REY_CTRL_1 = """\
func sum(values: Vec<int>): int {
    var total = 0;
    for value in values {
        total += value;
    }
    return total;
}

func main(): void {
    var numbers: Vec<int> = [2, 4, 6];
    println("sum = {sum(numbers)}");
}
"""

_REY_CTRL_2 = """\
enum State {
    Ready,
    Waiting,
}

struct Point {
    pub x: int,
    pub y: int,
}

func status(state: State): string {
    match state {
        State::Ready => { return "ready"; },
        State::Waiting => { return "waiting"; },
    }
}

func main(): void {
    var point = Point { x: 3, y: 4 };
    println("{status(State::Ready)}:{point.x + point.y}");
}
"""

_REY_CTRL_3 = """\
func fib(n: int): int {
    if n <= 1 {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

func unwrap_or(opt: Option<int>, fallback: int): int {
    match opt {
        Some(v) => { return v; },
        None => { return fallback; },
    }
}

func main(): void {
    var a = fib(10);
    var b = unwrap_or(None, 99);
    println("{a}:{b}");
}
"""

_SKEIN_CTRL_1 = """\
fn total(xs: [Int]) -> Int {
  xs
    | where \\odd
    | map (2 *)
    | sum
}

fn main() {
  println(total([1, 2, 3, 4, 5]))
}
"""

_SKEIN_CTRL_2 = """\
fact parent("Alice", "Bob")
fact parent("Bob", "Carol")
rel ancestor(X, Y) :- parent(X, Y)
rel ancestor(X, Z) :- parent(X, Y), ancestor(Y, Z)

fn main() {
  let rows = solve ancestor("Alice", Who?)
  let info = %{ count: len(rows) }
  println("{info.count}:{rows[0][\"Who\"]}:{rows[1][\"Who\"]}")
}
"""

_SKEIN_CTRL_3 = """\
linear type Ticket = Int

fn use_ticket(t: Ticket) -> Int {
  return t + 2
}

fn bump(r: &mut Int) {
  *r := *r + 10
}

fn safe_div(a: Int, b: Int) -> Result<Int, Str> {
  if b == 0 {
    return Err("div0")
  }
  return Ok(a / b)
}

fn run_calc() -> Result<Int, Str> {
  let q = safe_div(60, 2)?
  let mut x = q
  bump(&mut x)
  let t: Ticket = x
  return Ok(use_ticket(t))
}

fn main() {
  let res = match run_calc() {
    Ok(v) => v,
    Err(e) => 0
  }
  println(res)
}
"""

_RIU_CTRL_1 = """\
; Riu example from specification

fn add(a i32, b i32) i32 = a + b

fn main() {
  let a = add(1, 2)
  println(a.to_string())

  let max = if a > 0 { a } else { -a }
  println(max.to_string())
}
"""

_RIU_CTRL_2 = """\
struct Vec2 {
  x i32,
  y i32,
}

fn Vec2.dot(self, ox i32, oy i32) i32 = self.x * ox + self.y * oy

fn main() {
  let v = Vec2 { x: 3, y: 4 }
  let mut i = 1
  let mut acc = 0
  while i <= 5 {
    acc += i
    i += 1
  }
  println(v.dot(2, 5).to_string() + ":" + acc.to_string())
}
"""

_RIU_CTRL_3 = """\
fn fact(n i32) i32 {
  if n <= 1 { 1 } else { n * fact(n - 1) }
}

fn main() {
  let xs = [5, 10, 15, 20]
  println(fact(6).to_string() + ":" + xs[3].to_string())
}
"""

_JAJAJA_CTRL_1 = """\
jaja::=~Hello, world!
j::=~  
::=
jaja j
"""

_JAJAJA_CTRL_2 = """\
# Binary incrementer via Markov rewriting (_1011+ -> 1100)
+::=c
1c::=c0
0c::=1
c::=1
out1::=~1
out0::=~0
_1::=out1 _
_0::=out0 _
_::=~
::=
_1011+
"""

_JAJAJA_CTRL_3 = """\
# Command router
# Ignore comments
hello::=~OK:HI
bye::=~OK:BYE
::=
bye
"""

_HULK_CTRL_1 = """\
function factorial(n) => if (n == 0) 1 else n * factorial(n - 1);
print(factorial(5));
"""

_HULK_CTRL_2 = """\
let x = 42, name = "HULK" in print("Hello " @ name @ " " @ x);
print(sin(PI / 2));
"""

_HULK_CTRL_3 = """\
let a = 2 in let b = a ^ 4 + 1 in print(b @ ":" @ sqrt(25));
"""

_TOYLANG1_CTRL_1 = """\
fn calc(int a, int b) {
    int x;
    x = (a + b) * 2;
    return x - 3;
};

fn main() {
    int res;
    res = calc(4, 5);
    print(res);
};
"""

_TOYLANG1_CTRL_2 = """\
fn greet(string tag) {
    print("foo\\"bar \\\\some thing");
    print(tag);
};

fn main() {
    greet("ok");
};
"""

_TOYLANG1_CTRL_3 = """\
fn step(int n) {
    int y;
    y = (n + 10) * 2 / 2;
    print(y);
};

step(10);
step(25);
"""


SPECS = {
    'rey82061': (
        'rey',
        'Rey statically typed language (func/var/Vec<int>/for-in/struct/enum/match/Option/{expr} interpolation/println) / CPython WASI',
        'https://github.com/rey-language/rey',
        [
            (_REY_CTRL_1, 'sum = 12\n'),
            (_REY_CTRL_2, 'ready:7\n'),
            (_REY_CTRL_3, '55:99\n'),
        ],
        [
            'func helper(): int {\n    return 1;\n}\n',
            'func main(): void {\n    println(unknown_var);\n}\n',
        ],
    ),
    'skein82061': (
        'skein',
        'Skein pipeline/linear-type/logic language (fn/where/map/sum/sections/&mut/linear/solve/println) / CPython WASI',
        'https://github.com/JustNekoTime/skein',
        [
            (_SKEIN_CTRL_1, '18\n'),
            (_SKEIN_CTRL_2, '2:Bob:Carol\n'),
            (_SKEIN_CTRL_3, '42\n'),
        ],
        [
            'linear type Ticket = Int\nfn main() {\n  let t: Ticket = 7\n}\n',
            'fn main() {\n  println("unclosed)\n}\n',
        ],
    ),
    'riu82061': (
        'riu',
        'Riu statically typed language (; comments/fn expr & block/let/if-else exprs/struct/methods/to_string/println) / CPython WASI',
        'https://github.com/riu-lang/riu',
        [
            (_RIU_CTRL_1, '3\n3\n'),
            (_RIU_CTRL_2, '26:15\n'),
            (_RIU_CTRL_3, '720:20\n'),
        ],
        [
            'fn main() {\n  let x = 1\n  x = 2\n}\n',
            'fn helper() i32 = 42\n',
        ],
    ),
    'jajaja82061': (
        'JAJAJA',
        'JAJAJA Markov string-rewriting esolang (lhs::=rhs, lhs::=~text, ::= separator, # comments) / CPython WASI',
        'https://github.com/DannyBaanks/JAJAJA',
        [
            (_JAJAJA_CTRL_1, 'Hello, world!  '),
            (_JAJAJA_CTRL_2, '1100\n'),
            (_JAJAJA_CTRL_3, 'OK:BYE'),
        ],
        [
            'jaja::=jajajaja\n::=\njaja\n',
            'missing_separator_here\n',
        ],
    ),
    'hulk82061': (
        'Hulk-PRO-2023',
        'HULK expression language (let-in/function =>/if-else/@ concat/math builtins/print) / CPython WASI',
        'https://github.com/abelponce03/Hulk-PRO-2023',
        [
            (_HULK_CTRL_1, '120\n'),
            (_HULK_CTRL_2, 'Hello HULK 42\n1\n'),
            (_HULK_CTRL_3, '17:5\n'),
        ],
        [
            'print(undeclared_var);\n',
            'print(1 + );\n',
        ],
    ),
    'toylangone82061': (
        'toylang1',
        'Toylang1 procedural language (fn decls & calls/typed local decls/assignments/arithmetic/return/print) / CPython WASI',
        'https://github.com/hkoosha/toylang1',
        [
            (_TOYLANG1_CTRL_1, '15\n'),
            (_TOYLANG1_CTRL_2, 'foo"bar \\some thing\nok\n'),
            (_TOYLANG1_CTRL_3, '20\n35\n'),
        ],
        [
            'fn main() {\n    x1 = 1 * 30;\n};\n',
            'fn main() {\n    int x;\n    x = 10 / 0;\n};\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82061a.py', k], tests, ref)
