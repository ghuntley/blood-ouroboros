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


def _escape_cbcvm(s):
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
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_cbcvm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'print("{_escape_cbcvm(left)}{D}{_escape_cbcvm(right)}");\n'
    return _make_source(raw, code, 'cbcvm81022')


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
    'cbcvm81022': emit_cbcvm,
}

# Control 1: Shared mutable closure state, recursion, hex literals, and for-loop
_CTRL_CLOSURE = """\
# Closure and recursion test
function make_pair(start) {
  let x = start;
  function inc(d) {
    x += d;
    return x;
  }
  function get() {
    return x;
  }
  return [inc, get];
}

function fact(n) {
  if (n <= 1) { return 1; }
  return n * fact(n - 1);
}

let [inc, get] = make_pair(0x10);
for (let i = 1; i <= 3; i++) {
  inc(i);
}
println(get(), ":", fact(5));
"""

# Control 2: Named & anonymous structs, structural equality, and destructuring
_CTRL_STRUCT = """\
struct Point { x, y }
let p1 = Point { x = 3 };
let p2 = Point { x = 3, y = null };
let { x, y } = p1;

function makestruct() { return struct { v = 7 }; }
println(p1 == p2, ",", makestruct() == makestruct(), ",", makestruct() == struct { v = 7 }, ",", x, ",", y);
"""

# Control 3: try/catch/throw, char/ord/chr, typeof, and apply
_CTRL_TRY = """\
function safe_div(a, b) {
  try {
    if (b == 0) { throw "zero"; }
    return a / b;
  } catch (e) {
    return e;
  }
}

function add3(a, b, c) { return a + b + c; }
let ch = chr(ord('A') + 2);
println(safe_div(10, 0), "|", safe_div(21, 5), "|", ch, "|", typeof(ch), "|", apply(add3, [10, 20, 12]));
"""

SPECS = {
    'cbcvm81022': (
        'c-bytecode-vm',
        'Dynamically-typed imperative language with closures, structs, arrays, and try/catch / CPython WASI',
        'https://github.com/p7g/c-bytecode-vm',
        [
            (_CTRL_CLOSURE, '22:120\n'),
            (_CTRL_STRUCT, 'true,true,false,3,null\n'),
            (_CTRL_TRY, 'zero|4|C|char|42\n'),
            (
                emit_cbcvm('a"b\\c\nd\t\'e\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\t\'e\nZ\n',
            ),
        ],
        [
            'let x = ;',
            'println(not_defined_var);',
            'let a = [1, 2]; println(a[5]);',
            'throw "boom";',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81022a.py', k], tests, ref)
