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


def emit_strash(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('strash wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print.text = '" + _escape_py_str(left) + D + _escape_py_str(right) + "'\n^print\n"
    return _make_source(raw, prog, 'strash91001')


def emit_mapscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MapScriptEngine wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() => int {\n'
        '  sys.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '  return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mapscript91001')


wrap = {
    'strash91001': emit_strash,
    'mapscript91001': emit_mapscript,
}


_STRASH_CTRL_1 = """\
// Recursive factorial + arithmetic/logic tests
fact ~
\tresult = '1'
\t(num > '0') & (
\t\tnum = num - '1'
\t\tresult = (num + '1') * ^.fact
\t)
\tresult

fact.num = '5'
append.0 = 'fact='
append.1 = ^fact
append.2 = ',sub='
append.3 = ('123' - '456')
append.4 = ',mul='
append.5 = ('123' * '456')
append.6 = ',div='
append.7 = ('123' / '456')
append.8 = ',mod='
append.9 = ('123' % '456')
append.10 = ',bad='
append.11 = ('123' + 'foo')
append.12 = ',logic='
append.13 = !('true' & 'false')
print.text = ^append
^print
"""

_STRASH_CTRL_2 = """\
// Loop $(...) + dynamic path indexing + short-circuit &
foo.bar = 'hi'
baz = 'bar'
sum = '0'
i = '1'
$(
\tsum = sum + i
\ti = i + '1'
\ti < '6'
)
ok = 'false'
(sum == '15') & (ok = 'yes')
append.0 = foo[baz]
append.1 = ':'
append.2 = sum
append.3 = ':'
append.4 = ok
print.text = ^append
^print
"""

_STRASH_CTRL_3 = """\
// Inline ~ function with parameter + VFS write/read + nested hash fields
chk ~ bar == '4'
chk.bar = '4'
a = '1'
b = '2'
a.c = '3'
write_file.path = 'lib.str'
write_file.text = 'saved_ok'
^write_file
read_file.path = 'lib.str'
append.0 = ^chk
append.1 = '|'
append.2 = (a + b + a.c)
append.3 = '|'
append.4 = ^read_file
print.text = ^append
^print
"""

_STRASH_CTRL_4 = """\
// Scope isolation and parent access with ^.helper
helper ~
\tx = x + '10'
\tx

helper.x = '7'
r1 = ^helper
r2 = ^helper
print.text = r1
^print
print.text = r2
^print
"""

_MAPSCRIPT_CTRL_1 = """\
fn addFunction(a: int, b: int) => int {
  return a + b
}

fn addOrSome() => int {
  var added: int = addFunction(10, 20)
  sys.println(added)
  return added
}

fn main() => int {
  var finalAdded: int = addOrSome()
  sys.println("final added is " + finalAdded)
  var division: int = finalAdded / 2
  sys.println("devided is " + division)
  return 0
}
"""

_MAPSCRIPT_CTRL_2 = """\
fn poly(x: int, y: int) => int {
  var t: int = (x * x) - (3 * y)
  return t + 7
}

fn main() => int {
  var a = poly(5, 2)
  var b = (a * 4) / 3
  var c = -b + 100
  sys.println(a)
  sys.println(b)
  sys.println(c)
  return 0
}
"""

_MAPSCRIPT_CTRL_3 = """\
fn tag(prefix, n: int) => string {
  return prefix + ":" + (n * 2)
}

fn main() => int {
  var x = 9
  x = x + 4
  sys.println(tag("val", x))
  sys.println("sum=" + (x + 7) + ",prod=" + (x * 3))
  return 0
}
"""

_MAPSCRIPT_CTRL_4 = """\
fn step1(v: int) => int {
  return v + 11
}

fn step2(a: int, b: int, c: int) => int {
  return step1(a) * b - c
}

fn main() => int {
  var res: int = step2(4, 3, 5)
  sys.println("res=" + res)
  return 0
}
"""


SPECS = {
    'strash91001': (
        'strash',
        'strash recursive string/hash-table language (dot/bracket paths, +-*/% == != < > & | !, & short-circuit, $(...) loops, ~ indented/inline blocks, ^ eval in scope, ^. parent, print/append/write_file/read_file) / CPython WASI',
        'https://github.com/SeanNikkel/strash',
        [
            (_STRASH_CTRL_1, 'fact=120,sub=-333,mul=56088,div=0.269737,mod=123,bad=,logic=true\n'),
            (_STRASH_CTRL_2, 'hi:15:yes\n'),
            (_STRASH_CTRL_3, 'true|6|saved_ok\n'),
            (_STRASH_CTRL_4, '17\n27\n'),
        ],
        [
            "print.text = 'unterminated\n^print\n",
            "$( x = '1'\n",
            "foo = '='\n^foo\n",
        ],
    ),
    'mapscript91001': (
        'MapScriptEngine',
        'MapScriptEngine scripting language (fn name(params) => type, var local declarations, arithmetic +-*/ and string + concatenation, return, sys.println, fn main() => int) / CPython WASI',
        'https://github.com/Maploop/MapScriptEngine',
        [
            (_MAPSCRIPT_CTRL_1, '30\nfinal added is 30\ndevided is 15\n'),
            (_MAPSCRIPT_CTRL_2, '26\n34\n66\n'),
            (_MAPSCRIPT_CTRL_3, 'val:26\nsum=20,prod=39\n'),
            (_MAPSCRIPT_CTRL_4, 'res=40\n'),
        ],
        [
            'fn helper(x: int) => int {\n  return x + 1\n}\n',
            'fn main() => int {\n  sys.println(missingVar)\n  return 0\n}\n',
            'fn main() => int {\n  var z: int = 10 / 0\n  return z\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91001a.py', k], tests, ref)
