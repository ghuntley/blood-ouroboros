import json
import re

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


def _escape_json_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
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


def _lod_quote_chunks(s):
    if not s:
        return []
    parts = []
    i = 0
    n = len(s)
    while i < n:
        dq = s.find('"', i)
        if dq == -1:
            parts.append('"' + s[i:] + '"')
            break
        sq = s.find("'", i)
        if sq == -1:
            parts.append("'" + s[i:] + "'")
            break
        if dq > sq:
            parts.append('"' + s[i:dq] + '"')
            i = dq
        else:
            parts.append("'" + s[i:sq] + "'")
            i = sq
    return parts


def emit_lod(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    ldq = left.rfind('"')
    if ldq == -1:
        left_head, left_tail = '', left
    else:
        left_head, left_tail = left[:ldq + 1], left[ldq + 1:]
    rdq = right.find('"')
    if rdq == -1:
        right_head, right_tail = right, ''
    else:
        right_head, right_tail = right[:rdq], right[rdq:]
    chunks = _lod_quote_chunks(left_head)
    chunks.append('"' + left_tail + D + right_head + '"')
    chunks.extend(_lod_quote_chunks(right_tail))
    prog = ' + '.join(chunks) + '\n'
    return _make_source(raw, prog, 'lod82023')


def emit_noreturn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fun Main() do\n'
        '  Output("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'endfun\n'
        'Main()\n'
    )
    return _make_source(raw, prog, 'noreturn82023')


def emit_pjharpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PJHarpy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    if re.fullmatch(r'\$[A-Za-z_][A-Za-z0-9_]*', left + right):
        arg_expr = '{"+": ["$", "' + _escape_json_str(left[1:]) + D + _escape_json_str(right) + '"]}'
    else:
        arg_expr = '"' + _escape_json_str(left) + D + _escape_json_str(right) + '"'
    prog = '[{"function_call": ["print", [' + arg_expr + ']]}]\n'
    return _make_source(raw, prog, 'pjharpy82023')


wrap = {
    'lod82023': emit_lod,
    'noreturn82023': emit_noreturn,
    'pjharpy82023': emit_pjharpy,
}


# --- Positive controls & negative checks ---

_LOD_CTRL_1 = """\
top3 ~ max(2d1 + [5, 2, 8, 1], 3)
pick ~ par(a, b){ a * 1d1 + b * 2d1 }
sum(top3) + sum(pick(2, 3))
"""

_LOD_CTRL_2 = """\
w ~ {1:'alpha', 3:'beta'}
p ~ {
    hp = 10
    name = 'unset'
}
hero = p
hero.name = w[2]
if hero.hp < 5
    'low'
elif hero.hp == 10
    hero.name + ':ok'
else
    'high'
done
"""

_LOD_CTRL_3 = """\
i = 0
acc = 0
while i < 6
    i++
    if i == 3
        continue
    done
    if i == 6
        break
    done
    acc += if (i % 2 == 0) i * 10 else i
done
yield acc
"""

_NORETURN_CTRL_1 = """\
fun Fib
  (0) do
    next Fib(0, 0, 1);
  (X) when is_int(X), X > 0 do
    next Fib(X, X, 0);
  (X0, 0, Acc) do
    OutputLine("Fib(" + to_str(X0) + ") is " + to_str(Acc));
  (X0, X, Acc) do
    X - 1 in Xn,
    Fib(X0, Xn, Acc + X)
endfun

Fib(0)
Fib(2)
Fib(4)
"""

_NORETURN_CTRL_2 = """\
module App{version: "1.0"} begin
  fun Step(N) do
    next .Emit("v1:", N)
  endfun
  fun Emit(Tag, N) do
    OutputLine(Tag + to_str(N * 2))
  endfun
endmodule

App.Step(3)

module App{version: "2.0"} begin
  fun Step(N) do
    next .Emit("v2:", N + 10)
  endfun
  fun Emit(Tag, N) do
    OutputLine(Tag + to_str(N))
  endfun
endmodule

App.Step(3)
"""

_NORETURN_CTRL_3 = """\
fun Pair
  (X, X) do
    Output("eq=" + to_str(X) + ";");
  (A, B) when A < B do
    Output("lt=" + to_str(B - A) + ";"),
    next Pair(B, B);
  (A, B) do
    nothing
endfun

Pair(3, 5)
Pair(9, 2)
"""

_PJHARPY_CTRL_1 = json.dumps([
    {
        'function': 'fib',
        'params': ['n'],
        'body': [
            {
                'if': {
                    'condition': {'<=': ['$n', 1]},
                    'then': [{'return': '$n'}],
                    'else': [
                        {
                            'var': 'a',
                            'value': {'function_call': ['fib', [{'-': ['$n', 1]}]]},
                        },
                        {
                            'var': 'b',
                            'value': {'function_call': ['fib', [{'-': ['$n', 2]}]]},
                        },
                        {'return': {'+': ['$a', '$b']}},
                    ],
                }
            }
        ],
    },
    {
        'if': {
            'condition': {'==': ['$__name__', '__main__']},
            'then': [
                {'function_call': ['print', [{'function_call': ['fib', [7]]}]]},
            ],
            'else': [],
        }
    },
], indent=2) + '\n'

_PJHARPY_CTRL_2 = json.dumps([
    {'var': 'i', 'value': 1},
    {'var': 'acc', 'value': 0},
    {
        'while': {
            'condition': {'<=': ['$i', 5]},
            'body': [
                {'var': 'acc', 'value': {'+': ['$acc', '$i']}},
                {'var': 'i', 'value': {'+': ['$i', 1]}},
            ],
        }
    },
    {'var': 'prod', 'value': 1},
    {
        'for': {
            'var': 'k',
            'iterable': {'function_call': ['range', [2, 5]]},
            'body': [
                {'var': 'prod', 'value': {'*': ['$prod', '$k']}},
            ],
        }
    },
    {
        'if': {
            'condition': {'and': [{'==': ['$acc', 15]}, {'or': [{'==': ['$prod', 24]}, False]}]},
            'then': [{'function_call': ['print', ['ok', '$acc', '$prod']]}],
            'else': [{'function_call': ['print', ['fail']]}],
        }
    },
], indent=2) + '\n'

_PJHARPY_CTRL_3 = json.dumps([
    {
        'var': 'evens_sq',
        'value': {
            'list_comp': {
                'target': {'*': ['$x', '$x']},
                'var': 'x',
                'iter': {'function_call': ['range', [1, 7]]},
                'if': {'==': [{'%': ['$x', 2]}, 0]},
            }
        },
    },
    {
        'function_call': [
            'print',
            [
                {'+': ['count=', {'function_call': ['str', [{'function_call': ['len', ['$evens_sq']]}]]}]},
                '$evens_sq',
            ],
        ]
    },
], indent=2) + '\n'


SPECS = {
    'lod82023': (
        'language-of-dice',
        'Language of Dice probabilistic language (NdM rolls, sum/min/max, =/~/par, weighted sets, structs, if/elif/else/done, while/done, yield, .) / CPython WASI',
        'https://github.com/arendsee/language-of-dice',
        [
            (_LOD_CTRL_1, '23'),
            (_LOD_CTRL_2, 'beta:ok'),
            (_LOD_CTRL_3, '66'),
        ],
        [
            "w ~ {1:'a', 3:'b'}\nw[5]\n",
            'x = 10 / 0\nx\n',
        ],
    ),
    'noreturn82023': (
        'noreturn',
        'NoReturn forward-call queue language (fun/endfun pattern clauses, when guards, next dispatch, module/endmodule hot updates, in, Output/OutputLine) / CPython WASI',
        'https://github.com/pointof/noreturn',
        [
            (_NORETURN_CTRL_1, 'Fib(0) is 1\nFib(2) is 3\nFib(4) is 10\n'),
            (_NORETURN_CTRL_2, 'v1:6\nv2:13\n'),
            (_NORETURN_CTRL_3, 'lt=2;eq=5;'),
        ],
        [
            'fun OnlyZero\n  (0) do OutputLine("ok")\nendfun\nOnlyZero(1)\n',
            'fun Broken() do\n  OutputLine("x")\nBroken()\n',
        ],
    ),
    'pjharpy82023': (
        'PJHarpy',
        'PJHarpy executable JSON-AST language (var, function/return, function_call, if/then/else, while, for, list_comp, $var refs, print) / CPython WASI',
        'https://github.com/Dcohen52/PJHarpy',
        [
            (_PJHARPY_CTRL_1, '13\n'),
            (_PJHARPY_CTRL_2, 'ok 15 24\n'),
            (_PJHARPY_CTRL_3, 'count=3 [4, 16, 36]\n'),
        ],
        [
            '[{"function_call": ["print", ["$missing_var"]]}]\n',
            '[{"var": "x", "value": 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82023a.py', k], tests, ref)
