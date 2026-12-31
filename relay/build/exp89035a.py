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


def emit_gampil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printf ["%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '"]\n'
    return _make_source(raw, prog, 'gampil89035')


def emit_lzy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lzy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'lzy89035')


wrap = {
    'gampil89035': emit_gampil,
    'lzy89035': emit_lzy,
}


_GAMPIL_CTRL_1 = """\
\\ Multi-guard if/but/else and + typed & let declarations
num16 x be 5
let tag be "v="
eax reg be 20

if x >= 5:
    printf ["%s", "ge5|"]
but
x = 5:
    printf ["%s", "eq5|"]
but
else and x <= 5:
    printf ["%s", "le5|"]
but
ok

if x > 10:
    printf ["%s", "gt10"]
but
else and reg = 20:
    printf ["%s%d\\n", tag, reg]
but
ok
"""

_GAMPIL_CTRL_2 = """\
`
Multi-line comment in Gampil
testing functions, recursion, and semicolons
`
num16 add[int a, int b]:
    return a + b
ok

num32 fact[int n]:
    if n <= 1:
        return 1
    but
    else and n > 1:
        return n * fact[n - 1]
    but
    ok
ok

num16 s be add[2, 3]; printf ["sum=%d,", s]
printf ["fact=%d\\n", fact[5]]
"""

_GAMPIL_CTRL_3 = """\
num16(5) arrayNum be {1, 3, 5, 7, 9}
printf ["%d:", arrayNum(2)]
arrayNum(2) be 42
redo arrayNum as int i:
    printf ["%d", i]
ok
printf ["\\n"]
"""

_GAMPIL_CTRL_4 = """\
num16 a be 12
num16 b be 5
printf ["%d,", (a + b) * 2 - a / 3]
printf ["%d,", a % b]
printf ["%d,", 2 ^ 4]
printf ["%d,", (6 | 3)]
printf ["%d,", (6 || 3)]
printf ["%d,", (6 & 3)]
printf ["%d,", (3 << 2)]
printf ["%d,", (12 >> 1)]
if (a ! b) and (not bitOff):
    printf ["ok\\n"]
ok
"""

_LZY_CTRL_1 = """\
# Binary search + strict types + no truthiness
function binary_search(sorted_items, wanted)
    low = 0
    high = length(sorted_items) - 1

    while low <= high
        middle = floor((low + high) / 2)
        found = sorted_items[middle]

        if found == wanted
            return middle
        else if found < wanted
            low = middle + 1
        else
            high = middle - 1

    return nothing

say binary_search([1, 3, 5, 7, 9, 11, 13], 7)
say binary_search([1, 3, 5], 4)
say 6 / 2
"""

_LZY_CTRL_2 = """\
# Case-insensitive identifiers + lists & maps
Jobs = []

function add_job(list_of_jobs, title)
    append(list_of_jobs, { "title": title, "done": false })

function finish_job(list_of_jobs, title)
    for job in list_of_jobs
        if job.title == title
            job.done = true
            return true
    return false

add_job(jobs, "Write lexer")
add_job(JOBS, "Write parser")
finish_job(jobs, "Write lexer")

Total = 0
for job in jobs
    total = TOTAL + 1
    if job.done
        say "[x] " + job.title
    else
        say "[ ] " + job.title
say "Total:", total
"""

_LZY_CTRL_3 = """\
# Log analyser builtins: field_after, contains, sort, keys, text, number
log_lines = [
    "Failed password for admin from 10.0.0.2 port 22",
    "Accepted password for bob from 10.0.0.9 port 22",
    "Failed password for root from 10.0.0.1 port 22",
    "Failed password for guest from 10.0.0.2 port 22"
]
failures = {}
alert_threshold = number("2")

for line in log_lines
    src = field_after(line, "from")
    if src == nothing
        continue
    if contains(line, "Failed password")
        if contains(failures, src)
            failures[src] = failures[src] + 1
        else
            failures[src] = 1

for addr in sort(keys(failures))
    if failures[addr] >= alert_threshold
        say "[high] " + text(failures[addr]) + " failed logins from " + addr
"""

_LZY_CTRL_4 = """\
# Closures, recursion, break, boolean operators
function make_adder(base)
    function adder(delta)
        return base + delta
    return adder

add10 = make_adder(10)

function fib(n)
    if n < 2
        return n
    return fib(n - 1) + fib(n - 2)

out = []
i = 0
while true
    if i >= 6
        break
    if (i == 1 or i == 4) and not false
        append(out, add10(fib(i)))
    i = i + 1

say out[0], out[1], fib(7)
"""


SPECS = {
    'gampil89035': (
        'Gampil-Programming-Language',
        'Gampil Python/Assembly-inspired algorithm language (be decls, :...ok blocks, multi-guard if/but/else and, redo loops, arrays, functions, printf) / CPython WASI',
        'https://github.com/RobinMubarok/Gampil-Programming-Language',
        [
            (_GAMPIL_CTRL_1, 'ge5|eq5|v=20\n'),
            (_GAMPIL_CTRL_2, 'sum=5,fact=120\n'),
            (_GAMPIL_CTRL_3, '5:134279\n'),
            (_GAMPIL_CTRL_4, '30,2,16,7,5,2,12,6,ok\n'),
        ],
        [
            'undeclaredVar be 5\n',
            'num16 z be 10 / 0\nprintf ["%d", z]\n',
            'if bitOn:\nprintf ["unclosed"]\n',
        ],
    ),
    'lzy89035': (
        'lzy',
        'LZY indentation-based language (case-insensitive names, strict types, no truthiness, lists/maps, closures, if/else if/else, while/for, say) / CPython WASI',
        'https://github.com/rishav9713/lzy',
        [
            (_LZY_CTRL_1, '3\nnothing\n3\n'),
            (_LZY_CTRL_2, '[x] Write lexer\n[ ] Write parser\nTotal: 2\n'),
            (_LZY_CTRL_3, '[high] 2 failed logins from 10.0.0.2\n'),
            (_LZY_CTRL_4, '11 13 13\n'),
        ],
        [
            'say 1 + "1"\n',
            'count = 1\nif count\n    say "truthy"\n',
            'say missing_symbol\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89035a.py', k], tests, ref)
