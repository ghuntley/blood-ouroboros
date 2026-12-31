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


def emit_huaben(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    joined_no_d = left + right
    if "'" not in raw and "'" not in joined_no_d:
        pad = ''
    else:
        k = 1
        while (
            ("'" + '%' * k) in raw
            or ('%' * k + "'") in raw
            or ("'" + '%' * k) in joined_no_d
        ):
            k += 1
        pad = '%' * k
    prog = f"def main = {pad}'{left}{D}{right}'{pad}\n"
    return _make_source(raw, prog, 'huaben91006')


wrap = {
    'huaben91006': emit_huaben,
}


_HUABEN_CTRL_1 = """\
-- Template directives and list checks
def greet = \\target items -> %"Hello ${target}!
@if (hb.list.len items > 0)
Tasks:
@for (item in items)
  * ${item}
@end
@else
Empty!
@end
"%

def main = greet "Huaben" ["lex", "parse", "eval"]
"""

_HUABEN_CTRL_2 = """\
-- Curried lambdas, record destructuring, and pipeline |>
def nums = [1, 2, 3, 4, 5, 6]
def add = \\a b -> a + b
def user = { name = "Alice", age = 30 }
def describe = \\{ name, age } -> "${name} (${age})"

def total =
  nums
    |> hb.list.filter (\\x -> x > 2)
    |> hb.list.fold add 0

def main = "${describe user} sum=${total}\n"
"""

_HUABEN_CTRL_3 = """\
-- Generative nominal sealing via brand
def (sql, _, unseal_sql) = brand { name = "Sql" }

def query_user = \\user_input ->
  sql::%"SELECT * FROM users WHERE name = ${user_input}"%

def render_sql = \\q ->
  (unseal_sql q) {
    init = { query = "", params = [] },
    onText = \\acc txt -> { query = "${acc.query}${txt}", params = acc.params },
    onInterp = \\acc val -> { query = "${acc.query}?", params = acc.params ++ [val] }
  }

def main =
  let evil = "admin' OR '1'='1",
      res = render_sql (query_user evil)
  in %"SQL: ${res.query} | Params: ${hb.str res.params}\n"%
"""

_HUABEN_CTRL_4 = """\
-- std/string import, percent-widened raw strings, template escapes, recursion
import 'std/string' as str

def fib = \\n -> if n <= 1 then n else fib (n - 1) + fib (n - 2)
def raw_ex = %%'C:\\bin '% ok'%%
def parts = str.split '.' '127.0.0.1'

def main = %"raw=${raw_ex} esc=$${x}
@@literal
fib7=${fib 7} parts=${hb.str parts}
"%
"""


SPECS = {
    'huaben91006': (
        'huaben',
        'Huaben deterministic functional scripting language (def/let, curried lambdas, |>, percent-widened raw strings, @if/@for/${} templates, brand sealing, hb kernel) / CPython WASI',
        'https://github.com/lifeym/huaben',
        [
            (_HUABEN_CTRL_1, 'Hello Huaben!\nTasks:\n  * lex\n  * parse\n  * eval\n'),
            (_HUABEN_CTRL_2, 'Alice (30) sum=18\n'),
            (_HUABEN_CTRL_3, "SQL: SELECT * FROM users WHERE name = ? | Params: [%'admin' OR '1'='1'%]\n"),
            (_HUABEN_CTRL_4, "raw=C:\\bin '% ok esc=${x}\n@literal\nfib7=13 parts=['127', '0', '0', '1']\n"),
        ],
        [
            "def hb = 42\ndef main = 'fail'\n",
            "def (a, _, _) = brand { name = 'A' }\ndef (_, _, unseal_b) = brand { name = 'B' }\ndef main = (unseal_b (a::'hi')) { init = '', onText = \\acc t -> acc ++ t, onInterp = \\acc v -> acc }\n",
            "def main = %'unterminated raw string\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91006a.py', k], tests, ref)
