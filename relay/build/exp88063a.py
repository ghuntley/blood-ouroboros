D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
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


def emit_esperanto(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('esperanto print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'esperanto88063')


wrap = {
    'esperanto88063': emit_esperanto,
}


# --- Positive controls & negative checks ---

_ESPERANTO_CTRL_1 = """\
# Let bindings, optional annotations, recursion, and closures
let answer = 6 * 7;
let greeting: Str = "hello";
let add = fn(a: Int, b: Int) => a + b;
let rec factorial = fn(n: Int) -> Int =>
  if n <= 1 then 1 else n * factorial(n - 1);
let add5 = (fn(x: Int) -> (Int) -> Int => fn(y: Int) -> Int => x + y)(5);
print(factorial(10));
print(greeting ++ ", " ++ str(add5(add(1, 1))) ++ ", " ++ str(answer));
"""

_ESPERANTO_CTRL_2 = """\
# Arithmetic, modulo, comparisons, boolean operators, and composable print()
let a = 29;
let b = 6;
let ok = (a % b == 5) && (a / b == 4) && !(a < b || false);
let echoed = print(len("esperanto") + (if ok then 10 else 0));
print(str(ok) ++ ":" ++ str(echoed));
"""

_ESPERANTO_CTRL_3 = """\
# Higher-order functions, currying, and lexical shadowing
let apply2 = fn(f: (Int) -> Int, x: Int) -> Int => f(f(x));
let base = 10;
let add_base = fn(n: Int) -> Int => n + base;
let base = 999;
let rec fib = fn(n: Int) -> Int =>
  if n <= 1 then n else fib(n - 1) + fib(n - 2);
print(apply2(add_base, 3));
print(fib(8));
print(base != 10);
"""

_ESPERANTO_CTRL_4 = """\
# String escapes and multi-line concatenated output
let msg = "line1\\n\\t\\"quoted\\"\\\\end";
print(msg ++ " len=" ++ str(len(msg)));
"""


SPECS = {
    'esperanto88063': (
        'esperanto',
        'Esperanto statically-typed language with type inference (# comments, ;-terminated statements, Int/Bool/Str & function types, let/let rec, closures fn(...) [-> T] => body, if-then-else, + - * / % ++ == != < <= > >= && || !, print/len/str) / CPython WASI',
        'https://github.com/pavanchow/esperanto',
        [
            (_ESPERANTO_CTRL_1, '3628800\nhello, 7, 42\n'),
            (_ESPERANTO_CTRL_2, '19\ntrue:19\n'),
            (_ESPERANTO_CTRL_3, '23\n21\ntrue\n'),
            (_ESPERANTO_CTRL_4, 'line1\n\t"quoted"\\end len=19\n'),
        ],
        [
            'true + 1;',
            'if true then 1 else "x";',
            'let f = fn(n: Int) => n; f(true);',
            'let x = 5; x(3);',
            'print(1 / 0);',
            'let rec f = fn(n: Int) => n; f(1);',
            'print("missing semicolon")',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88063a.py', k], tests, ref)
