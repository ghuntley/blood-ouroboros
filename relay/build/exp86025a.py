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


def _escape_bloki(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '#':
            out.append('\\#')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_xhaust(s):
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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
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


def emit_bloki(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Bloki wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '[print "' + _escape_bloki(left) + D + _escape_bloki(right) + '"]\n'
    return _make_source(raw, prog, 'bloki86025')


def emit_xhaust(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'out(chars("' + _escape_xhaust(left) + D + _escape_xhaust(right) + '"));\n'
    return _make_source(raw, prog, 'xhaust86025')


wrap = {
    'bloki86025': emit_bloki,
    'xhaust86025': emit_xhaust,
}


# --- Positive controls for bloki ---

_BLOKI_CTRL_1 = """\
// Functions, currying, binary infix form, and comments
[fn sum [x y]
  [x + y]]
[let add-one [sum 1]]
[print [add-one 3]]
[print [10 + 32]]
"""

_BLOKI_CTRL_2 = """\
// Named parameters, string interpolation, and recursion
[fn make-user [name age]
  "#{name}:#{age}"]
[fn fact [n]
  [if [n <= 1]
    1
    [n * [fact [n - 1]]]]]
[print [make-user :age 18 :name "Mike"]]
[print [fact 5]]
"""

_BLOKI_CTRL_3 = """\
// Maybe, maybe-not, resolve, string/blank?, and str/length
[fn do-something-else []
  [print "fallback"]]
[fn foo [name]
  [if [[str/length name] > 3]
    [maybe "Name is #{name}"]
    [maybe-not]]]
[resolve [foo "Mike"]
  [print it]
  [do-something-else]]
[resolve [foo "Bo"]
  [print name]
  [do-something-else]]
[print [string/blank? "   "]]
"""

_BLOKI_CTRL_4 = """\
// Escapes, closures, and multi-statement bodies
[fn make-adder [k]
  [fn [x] [x + k]]]
[let plus7 [make-adder 7]]
[print "q=\\"ok\\"\\tline1\\nline2\\#lit:#{[plus7 8]}"]
"""


# --- Positive controls for Xhaust ---

_XHAUST_CTRL_1 = """\
// Integer depletion multiplication (7 * 6 = 42) and static exhaust
x = 7
y = 6
z = 0
exhaust x
{
  z = z + y
}
out(z)
out(chars(":"))
c = 1
exhaust 4
{
  c = c + 1
  out(c);
}
out(chars("\\n"))
"""

_XHAUST_CTRL_2 = """\
// List construction with ::, exhaust list depletion, and list formatting
s = <>
exhaust 5
{
  s = 3::s
}
out(s);
out(chars("|"))
lst = 1::2::3::4::5::<>
exhaust lst
{
  out(head(lst));
  out(chars(" "));
}
out(chars("\\n"))
"""

_XHAUST_CTRL_3 = """\
// Conditional if/else, == <>, chars head/tail, and b=-1 sentinel loop
ch = chars("Ab!")
out(head(ch))
out(tail(ch))
out(chars("|"))
z = 1::2::3::<>
b = -1
cnt = 0
exhaust b
{
  cnt = cnt + 1
  if (tail(z) == <>)
  {
    b = 0
  }
  else
  {
    z = tail(z)
  }
}
out(cnt)
out(chars("\\n"))
"""

_XHAUST_CTRL_4 = """\
// Escaped ASCII roundtrip via out(chars(...))
out(chars("A\\"B\\\\C\\tD\\n__X__\\n"))
"""


SPECS = {
    'bloki86025': (
        'bloki',
        'Block-structured functional language ([fn], [let], currying, binary infix, named params, [if], [maybe]/[resolve], #{...} interpolation) / CPython WASI',
        'https://github.com/gosukiwi/bloki',
        [
            (_BLOKI_CTRL_1, '4\n42\n'),
            (_BLOKI_CTRL_2, 'Mike:18\n120\n'),
            (_BLOKI_CTRL_3, 'Name is Mike\nfallback\ntrue\n'),
            (_BLOKI_CTRL_4, 'q="ok"\tline1\nline2#lit:15\n'),
        ],
        [
            '[fn foo [name] [if [[str/length name] > 3] "Name is #{name}" 18]]\n',
            '[let x 1] [let x 2]\n',
            '[print unknown_sym]\n',
            '[fn f [a b] [a + b]] [print [f 1 2]]\n',
        ],
    ),
    'xhaust86025': (
        'Xhaust',
        'Imperative list-and-counter depletion esolang (exhaust, ::, <>, head/tail, chars, out, if/else) / CPython WASI',
        'https://github.com/ReallySnazzy/Xhaust',
        [
            (_XHAUST_CTRL_1, '42:2345\n'),
            (_XHAUST_CTRL_2, '<3,3,3,3,3>|1 2 3 4 5 \n'),
            (_XHAUST_CTRL_3, 'Ab!|3\n'),
            (_XHAUST_CTRL_4, 'A"B\\C\tD\n__X__\n'),
        ],
        [
            'out(head(<>))\n',
            'out(tail(<>))\n',
            'out(missing_var)\n',
            'x = 1 / 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86025a.py', k], tests, ref)
