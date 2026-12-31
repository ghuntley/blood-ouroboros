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


def _escape_aprico_text(s):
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
            raise ValueError(f'Aprico text literal cannot encode control byte {o:#x}')
        else:
            out.append(c)
    return ''.join(out)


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
            raise ValueError(f'Syntax string literal cannot encode control byte {o:#x}')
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


def emit_aprico(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('aprico wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_aprico_text(left) + D + _escape_aprico_text(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'aprico88016')


def emit_syntax(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'syntax88016')


wrap = {
    'aprico88016': emit_aprico,
    'syntax88016': emit_syntax,
}


# --- Positive controls & negative checks ---

_APRICO_CTRL_1 = """\
// Recursion, forward calls, and if/else if/else
fn main() {
    print(fib(10));
    print(add(0x1_0, 0b1010));
}

fn fib(n: i32) -> i32 {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn add(a: i32, b: i32) -> i32 {
    return a + b;
}
"""

_APRICO_CTRL_2 = """\
/* Top-level consts, block shadowing, and while loop */
const LIMIT: i32 = 5 * 3;
const READY = true;

fn bump(x: i32) -> i32 {
    x = x + 1;
    return x;
}

fn main() {
    let x = 100;
    var sum = 0;
    var i = 1;
    while i <= 5 {
        sum = sum + i;
        i = bump(i);
    }
    {
        let x = 7;
        print(x);
    }
    print(x);
    print(sum);
    print(LIMIT == 15);
    print(!READY);
}
"""

_APRICO_CTRL_3 = """\
// Left-to-right call evaluation, i32 wrapping, and FizzBuzz subset
fn step(tag: i32, val: i32) -> i32 {
    print(tag);
    return val;
}

fn combine(a: i32, b: i32) -> i32 {
    return a * 10 + b;
}

fn main() {
    print(combine(step(1, 3), step(2, 4)));
    let max_i32 = 2_147_483_647;
    print(max_i32 + 1);
    print(-7 / 2);
    print(-7 % 2);
    print("ok\\tline\\nnext");
}
"""

_APRICO_CTRL_4 = """\
// Void function early return and nested conditionals
fn classify(n: i32) {
    if n % 15 == 0 {
        print("fizzbuzz");
        return;
    } else if n % 3 == 0 {
        print("fizz");
    } else if n % 5 == 0 {
        print("buzz");
    } else {
        print(n);
    }
}

fn main() {
    var k = 1;
    while k <= 6 {
        classify(k);
        k = k + 1;
    }
}
"""

_SYNTAX_CTRL_1 = """\
// Variables, constants, for loop, and custom print end
# Hash comment
/* Block comment */
fn main() {
  let myVar1 = 1;
  myVar2 = 10
  const PI = 3.14;
  for (let i = 0; i < 4; i++) {
    print(i, end="-");
  }
  println(myVar1 + myVar2);
  println(PI);
}
"""

_SYNTAX_CTRL_2 = """\
// Switch statement with || patterns and default
fn main() {
  for (let a = 1; a <= 4; a++) {
    switch (a) {
      1 || 3:
        println("odd");
        break;
      2 || 4:
        println("even");
        break;
      default:
        println("other");
        break;
    }
  }
}
"""

_SYNTAX_CTRL_3 = """\
// Arrays, objects, do-while, loop, while, and conditionals
fn main() {
  let arr = [10, [20, 30], 40];
  let obj = {
    name: "raj",
    age: 17,
    nested: { ok: true, },
  };
  println(arr[1][1] + obj.age);
  if (obj.nested.ok && obj.name == "raj") {
    println("matched");
  } else {
    println("nope");
  }
  do {
    println("Do");
  } while (true) {
    println("while");
    break;
  }
  let c = 0;
  loop {
    c++;
    if (c == 3) {
      break;
    }
  }
  println(c);
}
"""

_SYNTAX_CTRL_4 = """\
// Template literals and user-defined functions
fn fact(n) {
  if (n <= 1) {
    return 1;
  }
  return n * fact(n - 1);
}

fn main() {
  println(fact(6));
  print(`a
b`);
  println("");
  print(\"\"\"c
d\"\"\");
  println("");
}
"""

bad = {
    'aprico88016': [
        'fn main() { let x: bool = 1; }',
        'fn main() { let x = 1; x = 2; }',
        'fn bad(a: i32) -> i32 { if a > 0 { return 1; } } fn main() {}',
        'const C: i32 = 1 / 0; fn main() {}',
    ],
    'syntax88016': [
        'fn main() { const X = 1; X = 2; }',
        'fn main() { print("unterminated); }',
        'fn main() { /* unterminated }',
    ],
}

labels = {
    'aprico88016': ['aprico', 'Compiled systems language (fn/const/let/var/i32/bool/if-else/while/return/print) / Python WASM'],
    'syntax88016': ['Syntax', 'Raj imperative/structured language (fn/let/const/for/while/loop/do-while/switch/arrays/objects/print) / Python WASM'],
}


def register(reg):
    reg(
        'aprico88016',
        'python',
        ['-B', '/tools/exp88016a.py', 'aprico88016'],
        [
            (_APRICO_CTRL_1, '55\n26\n'),
            (_APRICO_CTRL_2, '7\n100\n15\ntrue\nfalse\n'),
            (_APRICO_CTRL_3, '1\n2\n34\n-2147483648\n-3\n-1\nok\tline\nnext\n'),
            (_APRICO_CTRL_4, '1\n2\nfizz\n4\nbuzz\nfizz\n'),
        ],
        'https://github.com/hey-arofia/aprico',
    )
    reg(
        'syntax88016',
        'python',
        ['-B', '/tools/exp88016a.py', 'syntax88016'],
        [
            (_SYNTAX_CTRL_1, '0-1-2-3-11\n3.14\n'),
            (_SYNTAX_CTRL_2, 'odd\neven\nodd\neven\n'),
            (_SYNTAX_CTRL_3, '47\nmatched\nDo\nwhile\n3\n'),
            (_SYNTAX_CTRL_4, '720\na\nb\nc\nd\n'),
        ],
        'https://github.com/rajlang/Syntax',
    )
