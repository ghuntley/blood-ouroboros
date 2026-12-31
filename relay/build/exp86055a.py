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


def emit_anotherpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ANother-Programming-Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'anotherpl86055')


def emit_netstack(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Netstack wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'netstack86055')


def emit_noc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('noc wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main = {\n'
        '    "' + _escape_c_double(left) + D + _escape_c_double(right) + '" putstrln\n'
        '}\n'
    )
    return _make_source(raw, prog, 'noc86055')


wrap = {
    'anotherpl86055': emit_anotherpl,
    'netstack86055': emit_netstack,
    'noc86055': emit_noc,
}


# --- Positive controls & negative checks ---

_APL_CTRL_1 = '"hi"rpu\n'

_APL_CTRL_2 = '"alpha""beta""gamma"0p<p1="BETA"np1\n'

_APL_CTRL_3 = '"AbCd"dpe1p2p"xyz"elpsx\n'

_APL_CTRL_4 = '"\\"one\\"ru"v\n'

_NETSTACK_CTRL_1 = '5 2 +\n'

_NETSTACK_CTRL_2 = '"5 5 +" parse eval\n'

_NETSTACK_CTRL_3 = """\
(
    ()
    (
        -- dup fib
        swap
        -- fib
        +
    )
    (dup 2 <) if
) .fib defn
6 fib
"""

_NETSTACK_CTRL_4 = """\
("gt3") ("lt4") ("7" parseint 3 >) if
"""

_NOC_CTRL_1 = """\
def fact = {
  dup
  [
    [[0] [pop 1]]
    [[_] [dup 1 - fact *]]
  ] case
}

def main = {
  6 fact print
}
"""

_NOC_CTRL_2 = """\
load std:stack
load std:bool

def mysteryNumber = { 45 }

def check = {
  ["Less!" putstrln] ["Greater!" putstrln] 3 -1 rotNM mysteryNumber < if
}

def main = {
  30 check
  60 check
}
"""

_NOC_CTRL_3 = """\
load seq
load char
load std:io

/* increment each char code by 1 */
def main = {
  "Abc"$ [ord 1 + chr] step
  quote swap quote swap <>
  swap quote swap <>
  tostr putstrln
  72 putchar
  105 putchar
  10 putchar
}
"""

_NOC_CTRL_4 = """\
load seq
load std:string

def main = {
  [10 20] 30 pushr
  popr print
  unquote + print
  "noc-" "ok" <> putstrln
}
"""


SPECS = {
    'anotherpl86055': (
        'ANother-Programming-Language',
        'Stack-based code-golfing language ("string", index, </> shift, x/r/u/d/e/v/l/n/s/p, number="string") / CPython WASI',
        'https://github.com/AMACB/ANother-Programming-Language',
        [
            (_APL_CTRL_1, 'ih\nIH\n'),
            (_APL_CTRL_2, 'alpha\nbeta\n3\nBETA\n'),
            (_APL_CTRL_3, 'abcd\nb\nc\n1\ny\n'),
            (_APL_CTRL_4, 'ENO\n'),
        ],
        [
            '"unterminated\n',
            '"onlyone"5p\n',
            '"bad"x\n',
        ],
    ),
    'netstack86055': (
        'Netstack',
        'Stack-based language with inner statements (...), .label defn, if, eval, parse, parseint, and arithmetic/comparison aliases / CPython WASI',
        'https://github.com/geluk/Netstack',
        [
            (_NETSTACK_CTRL_1, '7\n'),
            (_NETSTACK_CTRL_2, '10\n'),
            (_NETSTACK_CTRL_3, '8\n'),
            (_NETSTACK_CTRL_4, 'gt3\n'),
        ],
        [
            '(unclosed\n',
            'unknown_word\n',
            '1 0 /\n',
        ],
    ),
    'noc86055': (
        'noc',
        'Concatenative homoiconic stack language (load, def = { ... }, [...] quotes, case pattern matching, if, step, rotNM, seq/char/io) / CPython WASI',
        'https://github.com/noc-lang/noc',
        [
            (_NOC_CTRL_1, '720\n'),
            (_NOC_CTRL_2, 'Less!\nGreater!\n'),
            (_NOC_CTRL_3, 'Bcd\nHi\n'),
            (_NOC_CTRL_4, '30\n30\nnoc-ok\n'),
        ],
        [
            'def helper = { 1 }\n',
            'def main = { unknown_word }\n',
            'def main = { /* unterminated }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86055a.py', k], tests, ref)
