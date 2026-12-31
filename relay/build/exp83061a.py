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


def _escape_double(s):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and all(32 <= ord(c) < 127 for c in s)
    ):
        return s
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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


def emit_lamindz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lamin+DZ wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_double(left) + D + _escape_double(right) + '"\n'
    return _make_source(raw, prog, 'lamindz83061')


wrap = {
    'lamindz83061': emit_lamindz,
}


# --- Positive controls & negative checks ---

_LAMINDZ_CTRL_1 = """\
# Language tour: variables, lists, maps, functions, for-in, try/catch/throw
let name = "Lamin"
let skills = ["Python", "Linux"]
let user = {"name": name, "level": 1}
user["level"] += 1

func greet(who):
    return "Hello " + who

for skill in skills:
    say greet(name), "->", skill

try:
    throw "something broke"
catch problem:
    say problem, user["level"]
"""

_LAMINDZ_CTRL_2 = """\
# Recursion, closures, while/if/elif/else, break/continue, arithmetic operators
func make_acc(start):
    let total = start
    func add(delta):
        total += delta
        return total
    return add

func fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

let acc = make_acc(10)
let i = 0
while i < 6:
    i += 1
    if i == 3:
        continue
    if i == 6:
        break
    acc(i)

let val = acc(0)
if val > 25:
    say "big"
elif val == 22:
    say "acc=" + str(val), "fib7=" + str(fib(7)), "pow=" + str(2 ** 5 // 3 % 7)
else:
    say "other"
"""

_LAMINDZ_CTRL_3 = """\
# Unindented end-delimited blocks and German keywords
sei summe = 0
sei step = 1
wiederhole 5:
wenn step % 2 == 1 und step != 3:
summe += step
sonst:
summe += step * 10
ende
step += 1
ende
sag "summe=" + str(summe), wahr, falsch, nicht falsch, nichts
"""

_LAMINDZ_CTRL_4 = """\
# Method-call sugar x.f(a) == f(x, a) and built-in list/text/json helpers
func sq(n):
    return n * n

func is_even(n):
    return n % 2 == 0

let nums = range(1, 7)
let evens = nums.filter(is_even).map(sq)
let words = ["  alpha ", "beta"].map(trim).map(upper)
let joined = words.join("|").replace("BETA", "GAMMA")
let parsed = json_parse(json_text({"ok": true, "s": sum(evens)}))
say joined, parsed["s"], type(evens), len(nums), "A" in words
"""


SPECS = {
    'lamindz83061': (
        'lamin-dz',
        'Lamin+DZ scripting language (let/sei, func/funktion, say/sag, if/elif/else, while/for/repeat, indent+end blocks, try/catch/throw, closures, x.f(a) sugar) / CPython WASI',
        'https://github.com/lamin-16/lamin-dz',
        [
            (_LAMINDZ_CTRL_1, 'Hello Lamin -> Python\nHello Lamin -> Linux\nsomething broke 2\n'),
            (_LAMINDZ_CTRL_2, 'acc=22 fib7=13 pow=3\n'),
            (_LAMINDZ_CTRL_3, 'summe=96 true false true nothing\n'),
            (_LAMINDZ_CTRL_4, 'ALPHA|GAMMA 56 list 6 false\n'),
        ],
        [
            'let = 5\nsay 1\n',
            'if true:\nsay "missing end"\n',
            'say 10 / 0\n',
            'throw "uncaught"\n',
            'say missing_var\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83061a.py', k], tests, ref)
