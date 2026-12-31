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


def _escape_json_str(s):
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
            out.append('\\u%04x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_bloomx_str(s):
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


def emit_rungml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RunGML wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '["print","' + _escape_json_str(left) + D + _escape_json_str(right) + '"]\n'
    return _make_source(raw, prog, 'rungml87062')


def emit_bloomx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Bloom-X wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'write("' + _escape_bloomx_str(left) + D + _escape_bloomx_str(right) + '")\n'
    return _make_source(raw, prog, 'bloomx87062')


wrap = {
    'rungml87062': emit_rungml,
    'bloomx87062': emit_bloomx,
}


# --- Positive controls & negative checks ---

_RUNGML_CTRL_1 = """\
["last",
  ["print", "Hello, world!"],
  ["print", ["add", 2, 3]],
  ["print", [["string", "{0}{1}{2}", "a", "d", "d"], 10, 15]]
]
"""

_RUNGML_CTRL_2 = """\
["last",
  ["v", 0, 1]
  ["v", "0", 2]
  ["v", "foo", 19]
  ["v", "bar", 23]
  ["print", ["v", 0]]
  ["print", ["r", "add", "foo", "bar"]]
]
"""

_RUNGML_CTRL_3 = """\
["last",
  ["pass", ["v", "x", 7], ["v", "y", 8]],
  ["print", ["list", ["v", "x"], ["r", "add", "x", "y"]]],
  ["print", ["rgb", 255, 1, 0]]
]
"""

_RUNGML_CTRL_4 = r"""["last",
  ["v", "base", 40],
  ["print", ["munge", {
    "a": ["#!", "r", "add", "base", 2],
    "b": "#![\"string\", \"{0}-{1}\", \"ok\", [\"v\", \"base\"]]"
  }]]
]
"""

_BLOOMX_CTRL_1 = """\
letx name: "Kuro"
write(</"Hello, {name}!"/>)

func add(a: int, b: int = 2) -> int: [
    <~ a + b
]

letx nums: /[1, 2, 3]
(add(3, 4)) :> nums

letx total: 0
cycle each n in nums: [
    total = total + n
]

if total |> 10: [
    write(total)
    write("big")
]
"""

_BLOOMX_CTRL_2 = """\
// Recursion, while loop, and comparisons
func fact(n: int) -> int: [
    if n <| 2: [
        <~ 1
    ]
    <~ n * fact(n - 1)
]

letx i: 1
letx acc: 0
cycle while i <| 5: [
    acc = acc + fact(i)
    i = i + 1
]
write(acc)
if acc == 33: [
    write("exact")
]
else: [
    write("other")
]
"""

_BLOOMX_CTRL_3 = """\
// Closures, indexing, and string concatenation
func make_adder(base: int) -> int: [
    func inner(delta: int) -> int: [
        <~ base + delta
    ]
    <~ inner
]

letx add10: make_adder(10)
letx items: /["alpha", "beta", "gamma"]
write(items[1] + ":" + </"{add10(5)}"/>)
write(len(items))
"""

_BLOOMX_CTRL_4 = """\
// Plain escapes and arithmetic precedence
letx x: 2 + 3 * 4 - 1
write("line1\\nline2\\t\\"ok\\"\\\\" + </"{x}"/>)
"""


SPECS = {
    'rungml87062': (
        'RunGML',
        'RunGML JSON-list Lisp-like runtime language (nested list eval, pass/last/list, v/r registers, add, string {0}, munge #!, print) / CPython WASI',
        'https://github.com/sdelaughter/RunGML',
        [
            (_RUNGML_CTRL_1, 'Hello, world!\n5\n25\n'),
            (_RUNGML_CTRL_2, '2\n42\n'),
            (_RUNGML_CTRL_3, '[7, 15]\n511\n'),
            (_RUNGML_CTRL_4, '{"a": 42, "b": "ok-40"}\n'),
        ],
        [
            '{"not": "a_list"}\n',
            '["nonexistent_op", 1, 2]\n',
            '["last", ["print", "unterminated"\n',
            '["r", "nonexistent_op", "foo"]\n',
        ],
    ),
    'bloomx87062': (
        'Bloom-X',
        'BloomX scripting language (letx/:, =, //, </"...{expr}..."/>, /[..], :>, func/->/<~, cycle each/while, if [..], <|/|>, write) / CPython WASI',
        'https://github.com/Aariz-Kurotsuki/Bloom-X',
        [
            (_BLOOMX_CTRL_1, 'Hello, Kuro!\n13\nbig\n'),
            (_BLOOMX_CTRL_2, '33\nexact\n'),
            (_BLOOMX_CTRL_3, 'beta:15\n3\n'),
            (_BLOOMX_CTRL_4, 'line1\nline2\t"ok"\\13\n'),
        ],
        [
            'write(undeclared_var)\n',
            'if 1 |> 0: [\nwrite("unclosed")\n',
            'letx x: 10\nwrite(x / 0)\n',
            'func f(a: int): [\n<~ a\n]\nwrite(f())\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87062a.py', k], tests, ref)
