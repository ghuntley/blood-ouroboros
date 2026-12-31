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


def _escape_portascript_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control character in portascript string: 0x{o:02x}')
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


def emit_portascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'print("'
        + _escape_portascript_dq(left)
        + "\" + '"
        + D
        + '\' + "'
        + _escape_portascript_dq(right)
        + '")\n'
    )
    return _make_source(raw, prog, 'porta91036')


wrap = {
    'porta91036': emit_portascript,
}


_PORTA_CTRL_1 = """\
# Functions, mutability, loops, interpolation, and list/string builtins
fn fib(n: int) -> int {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

let mut items = []
for i in range(0, 7) {
    items = append(items, str(fib(i)))
}
print("fib=" + join(items, ",") + "\\n")

let name = "world"
print("hi {name}\\t")
print('raw {name}\\n')
"""

_PORTA_CTRL_2 = """\
# Match arms, maps, coalesce ??, and while/break/continue
let mut counts = {alpha: 1, beta: 2}
counts["gamma"] = counts.alpha + counts.beta
for k in keys(counts) {
    match k {
        "alpha" => print("A:{counts[k]} ")
        "beta" | "gamma" => print("BG:{counts[k]} ")
        _ => print("other ")
    }
}
let fallback = env.MISSING_VAR ?? "default"
print("\\nenv={fallback}\\n")

let mut x = 0
let mut acc = 0
while x < 10 {
    x = x + 1
    if x % 2 == 0 {
        continue
    }
    if x > 7 {
        break
    }
    acc = acc + x
}
print("acc={acc}\\n")
"""

_PORTA_CTRL_3 = """\
# Command pipelines, $() capture, try, and ? suppression
let sorted = $(run echo "banana\\napple\\ncherry" | run sort)
for line in lines(sorted) {
    if starts_with(line, "a") or ends_with(line, "y") {
        run echo "keep:{line}"
    }
}
run false ?
let r = try run false
if not r.ok {
    print("caught code={r.code}\\n")
}
"""

_PORTA_CTRL_4 = """\
# Slices, list spread, and multiline raw strings
let nums = [10, 20, 30, 40]
let sub = nums[1..3]
run echo {sub...}
let doc = '''
    line1
    line2
    '''
print(doc + "\\n")
"""


SPECS = {
    'porta91036': (
        'portascript',
        'Portascript cross-platform scripting language (let/let mut, str/int/float/bool/list/map, "{expr}" interpolation + \\n/\\t/\\\\/\\{/\\" escapes, \'raw\' strings, if/elif/else, for/in, while, match, fn/return, run pipelines/$()/try/?, print) / CPython WASI',
        'https://github.com/brson/portascript',
        [
            (_PORTA_CTRL_1, 'fib=0,1,1,2,3,5,8\nhi world\traw {name}\\n'),
            (_PORTA_CTRL_2, 'A:1 BG:2 BG:3 \nenv=default\nacc=16\n'),
            (_PORTA_CTRL_3, 'keep:apple\nkeep:cherry\ncaught code=1\n'),
            (_PORTA_CTRL_4, '20 30\nline1\nline2\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'let x = 10 / 0\nprint(x)\n',
            'print("bad\\qescape")\n',
            'run false\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91036a.py', k], tests, ref)
