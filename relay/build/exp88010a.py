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


def _escape_astra_double(s):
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
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_vyrn_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit_astra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'entry "main";\n'
        'fn main(): void {\n'
        '  print("' + _escape_astra_double(left) + D + _escape_astra_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'astra88010')


def emit_vyrn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'io.write("' + _escape_vyrn_double(left) + D + _escape_vyrn_double(right) + '")\n'
    return _make_source(raw, prog, 'vyrn88010')


wrap = {
    'astra88010': emit_astra,
    'vyrn88010': emit_vyrn,
}


_ASTRA_CTRL_1 = """\
entry "main";
fn main(): void {
  // Arithmetic, ranges, compound assignments, and println formatting
  let acc: number = 2 ^ 5;
  acc += 10;
  acc -= 4;
  let total: number = 0;
  repeat 1..=5 as k {
    total += k;
  }
  println("acc=@ total=@ mod=@", acc, total, acc % 7);
}
"""

_ASTRA_CTRL_2 = """\
entry "run_arrays";
fn run_arrays(): void {
  let nums: array = [3, 1, 4, 1, 5];
  nums.reverse().push(9);
  let last: number = nums.pop();
  nums[0] = 7;
  let i: number = 0;
  let sum: number = 0;
  while (i < nums.length()) {
    if (nums[i] == 1) {
      i += 1;
      continue;
    }
    sum += nums[i];
    i += 1;
  }
  println("len=@ last=@ sum=@", nums.length(), last, sum);
}
"""

_ASTRA_CTRL_3 = """\
entry "main";
fn fib(n: number): number {
  if (n <= 1) {
    return n;
  } else {
    return fib(n - 1) + fib(n - 2);
  }
}
fn main(): void {
  let r: number = fib(7);
  let ok: bool = (r == 13) AND NOT (r < 10) || false;
  match r {
    0 => { println("zero"); }
    13 => { println("fib7=@ ok=@", r, ok); }
    _ => { println("other"); }
  }
}
"""

_ASTRA_CTRL_4 = """\
entry "main";
fn main(): void {
  let parsed: number = "42".to_number();
  let txt: string = (parsed + 8).to_string();
  let msg: string = "err";
  try {
    let bad: number = 10 / 0;
    println("@", bad);
  } on err {
    msg = "caught";
  }
  print("val=@ len=@ try=@\n", txt, txt.length(), msg);
}
"""

_VYRN_CTRL_1 = """\
-- vyrn: 12 strict
@doc("Compute scaled bonus.")
def calc(score: number, factor: number = 1.1) -> number
    return score * factor
end

const BASE: number = 100
let label: string = "bonus"
let res: number = calc(BASE)
let note: string = "ok"
note ..= "!"
print("Vyrn {label}={res} {note}")
"""

_VYRN_CTRL_2 = """\
-- vyrn: 12
let items = {10, 20, 30}
table.insert(items, 40)
let acc = 0
for i = 1, #items do
    if i == 2 then
        continue
    end
    acc += items[i]
end
let tag = ""
match acc
    case 80 then tag = "eighty"
    default then tag = "other"
end
print(table.concat(items, "-") .. ":" .. tag)
"""

_VYRN_CTRL_3 = """\
-- vyrn: 12 strict
enum Color: number
    Red = 1,
    Green,
    Blue
end

struct Point
    x: number = 0
    y: number = 0
    def norm2(self) -> number
        return self.x * self.x + self.y * self.y
    end
end

def make_acc(start: number)
    let cur = start
    return def(delta, ...)
        cur += delta + select('#', ...)
        return cur, cur * 2
    end
end

let p = Point{x = 3, y = 4}
let f = make_acc(10)
let a, b = f(5, "x", "y")
print("p={p:norm2()} a={a} b={b} c={Color.Blue}")
"""

_VYRN_CTRL_4 = """\
-- vyrn: 12
let bits = (0x0F & 0x0A) | (1 << 4)
let q, r = 17 // 5, 17 % 5
let ok, err = pcall(function() error("boom") end)
let payload = json.encode({1, 2, 3})
io.write(string.upper("vyrn") .. ":")
print(bits, q, r, ok, payload)
"""


SPECS = {
    'astra88010': (
        'Astra',
        'Astra interpreted language (entry, fn/return, let explicit types, number/bool/string/array/void, print/println @-formatting, if/else/while/repeat/match/try-on, .push/.pop/.reverse/.length/.to_number, .. / ..= ranges, AND/OR/NOT) / CPython WASI',
        'https://github.com/tomasvilhena/Astra',
        [
            (_ASTRA_CTRL_1, 'acc=38 total=15 mod=3\n'),
            (_ASTRA_CTRL_2, 'len=5 last=9 sum=14\n'),
            (_ASTRA_CTRL_3, 'fib7=13 ok=true\n'),
            (_ASTRA_CTRL_4, 'val=50 len=2 try=caught\n'),
        ],
        [
            'fn main(): void { println("no entry"); }\n',
            'entry "main";\nfn main(): void {\n  let x: number = 1\n}\n',
            'entry "main";\nfn main(): void {\n  let x: number = "bad";\n}\n',
            'entry "main";\nfn main(): void {\n  println("@", 10 / 0);\n}\n',
            'entry "missing";\nfn main(): void { println("hi"); }\n',
        ],
    ),
    'vyrn88010': (
        'Vyrn',
        'Vyrn scripting language (-- vyrn: 12 [strict], Lua 5.4 semantics with def/let/elif/const/continue/struct/enum/match, optional typing, {expr} string interpolation, default params, varargs, closures, bitwise/floor-div/concat, io.write/print/string/table/math/json) / CPython WASI',
        'https://github.com/jiowcl/Vyrn',
        [
            (_VYRN_CTRL_1, 'Vyrn bonus=110.0 ok!\n'),
            (_VYRN_CTRL_2, '10-20-30-40:eighty\n'),
            (_VYRN_CTRL_3, 'p=25 a=17 b=34 c=3\n'),
            (_VYRN_CTRL_4, 'VYRN:26\t3\t2\tfalse\t[1, 2, 3]\n'),
        ],
        [
            'if true print("missing then") end\n',
            '-- vyrn: 12 strict\nlet x: number = "not a number"\n',
            'const X = 1\nX = 2\n',
            'print(10 / 0)\n',
            'print("unterminated)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88010a.py', k], tests, ref)
