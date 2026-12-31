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


def emit_nous(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nous wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'ns wrap\n\n'
        'main with [Production]\n'
        '  println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '  0\n'
    )
    return _make_source(raw, prog, 'nouslang85038')


def emit_kevinscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('KevinScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'kevinscript85038')


wrap = {
    'nouslang85038': emit_nous,
    'kevinscript85038': emit_kevinscript,
}


# --- Positive controls & negative checks ---

_NOUS_CTRL_1 = """\
-- Constraint synthesis (zero body implementation) + require contracts
ns banking

fn transfer(from_bal: Int, amount: Int) -> Int
  require amount > 0
  require from_bal >= amount
  ensure result == from_bal - amount

fn tax(income: Int, rate: Int) -> Int
  require income >= 0
  require rate >= 0
  ensure result == (income * rate) / 100

main with [Production]
  let rem = transfer(1200, 350)
  let due = tax(rem, 10)
  println(int_to_text(rem - due))
"""

_NOUS_CTRL_2 = """\
-- Recursion, if-then-else, text_concat, and safe division
ns hello

fn greet(name: Text) -> Text
  text_concat("Hello, ", name)

fn factorial(n: Int) -> Int
  if n <= 1 then 1 else n * factorial(n - 1)

fn safe_divide(a: Int, b: Int) -> Int
  require b /= 0
  ensure result == a / b

main with [Production]
  println(greet("Nous"))
  let f = factorial(5)
  println(int_to_text(safe_divide(f, 4)))
"""

_NOUS_CTRL_3 = """\
-- Pipe operator chaining, state machine declaration, and runtime ensure
ns pipe_demo

state EmployeeStatus
  Onboarding -[activate]-> Active
  Active -[suspend]-> Suspended
  Active -[terminate]-> Terminated
  Suspended -[reactivate]-> Active

fn double(x: Int) -> Int
  ensure result == x + x

fn square(x: Int) -> Int
  ensure result == x * x

fn add(a: Int, b: Int) -> Int
  ensure result == a + b

fn checked_step(v: Int) -> Int
  ensure result > v
  v + 7

main with [Production]
  let piped = 5 |> double |> square |> add(10)
  println(int_to_text(checked_step(piped)))
"""

_NOUS_CTRL_4 = """\
-- Multi-step flow/saga with automatic reverse rollback on failure
ns saga_demo

fn step_log(msg: Text) -> Int
  effect Io.write
  println(msg)
  0

fn validate_order(total: Int) -> Result[Int, Text]
  if total > 0 then Ok(total) else Err("bad_total")

fn charge_payment(amt: Int) -> Result[Int, Text]
  if amt <= 500 then Ok(amt) else Err("limit_exceeded")

fn refund(amt: Int) -> Int
  step_log(text_concat("rollback:", int_to_text(amt)))

flow checkout(total: Int) -> Result[Int, Text]
  step validate =
    validate_order(total)?
    rollback: step_log("rollback:validate")
  step charge =
    charge_payment(validate_result)?
    rollback: refund(charge_result)

main with [Production]
  let ok_res = checkout(100)
  println(ok_res)
  let fail_res = checkout(900)
  println(fail_res)
"""

_KEVIN_CTRL_1 = """\
// Lists, indexing, item assignment, aliasing, floor division, and for-in loop
seq = [4, 8, 15, 16, 23, 42];
alias = seq;
alias.append(100);
seq[0] = 999;
total = 0;
for (item in seq) {
    total = total + item;
}
print(seq.size());
print(total);
print(-3 / 2);
print(15 % 2);
"""

_KEVIN_CTRL_2 = """\
// Classes, inheritance, __init__, methods, and dynamic Type(...)
class Fred {
    function speak(self) {
        print("Yabba dabba doo!");
    }
}

class Barney(Fred) {
    function __init__(self, label) {
        self.label = label;
    }
}

b = Barney("pal");
b.speak();
print(b.label);
Dyno = Type("Dyno", Object, ["durf", function(self) { return 23; }]);
d = Dyno();
print(d.durf());
print(Integer.type);
"""

_KEVIN_CTRL_3 = """\
// Functions, closures, anonymous functions, while loop, and boolean logic
function apply_each(value, functions) {
    for (func in functions) {
        value = func(value);
    }
    return value;
}

funcs = [function(x) { return x + 1; }, function(y) { return y * 2; }, function(z) { return z - 100; }];
res = apply_each(23, funcs);
x = 1;
acc = 0;
while (x < 20 and (x < 10 or x == 16)) {
    acc = acc + x;
    x = x * 2;
}
print(res);
print(acc);
"""

_KEVIN_CTRL_4 = """\
// List comprehensions and custom dunder operator overrides
class Box {
    function __init__(self, val) {
        self.val = val;
    }
    function __add__(self, other) {
        return Box(self.val + other.val);
    }
    function __eq__(self, other) {
        return self.val == other.val;
    }
    function __getitem__(self, idx) {
        return self.val + idx;
    }
}

xs = [1, 2, 3, 4];
ys = [a * 3 for a in xs];
b1 = Box(10);
b2 = Box(32);
b3 = b1 + b2;
print(ys);
print(b3 == Box(42));
print(b3[5]);
"""


SPECS = {
    'nouslang85038': (
        'nous-lang',
        'Nous constraint-synthesized verified language (ns/fn/require/ensure/state/flow-rollback/?/|> pipe/println) / CPython WASI',
        'https://github.com/barry3406/nous-lang',
        [
            (_NOUS_CTRL_1, '765\n'),
            (_NOUS_CTRL_2, 'Hello, Nous\n30\n'),
            (_NOUS_CTRL_3, '117\n'),
            (_NOUS_CTRL_4, 'Ok(100)\nrollback:validate\nErr(limit_exceeded)\n'),
        ],
        [
            'ns bad\nfn safe_div(a: Int, b: Int) -> Int\n  require b /= 0\n  ensure result == a / b\nmain with [Production]\n  println(int_to_text(safe_div(10, 0)))\n',
            'ns bad2\nfn broken(x: Int) -> Int\n  ensure result > x\n  x - 1\nmain with [Production]\n  println(int_to_text(broken(5)))\n',
            'ns bad3\nmain with [Production]\n  println(undefined_ident)\n',
        ],
    ),
    'kevinscript85038': (
        'KevinScript',
        'KevinScript Python/JS-inspired OOP language (Boolean/Integer floor-div/List/comprehensions/class/Type/closures/dunders/print) / CPython WASI',
        'https://github.com/kms70847/KevinScript',
        [
            (_KEVIN_CTRL_1, '7\n1203\n-2\n1\n'),
            (_KEVIN_CTRL_2, "Yabba dabba doo!\npal\n23\n<type 'Type'>\n"),
            (_KEVIN_CTRL_3, '-52\n31\n'),
            (_KEVIN_CTRL_4, '[3, 6, 9, 12]\nTrue\n47\n'),
        ],
        [
            'print(missing_variable);\n',
            'print(10 / 0);\n',
            'if (True) { print(1);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85038a.py', k], tests, ref)
