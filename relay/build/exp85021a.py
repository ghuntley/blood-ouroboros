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


def emit_sintaxiscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sintaxiscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'Program W {\n'
        '  Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'sinta85021')


wrap = {
    'sinta85021': emit_sintaxiscript,
}


# --- Positive controls & negative checks ---

_SINTA_CTRL_1 = """\
// Arithmetic operators, RAIZ, and multi-argument Print
Program arithDemo {
  var v1, v2, add, sub, prod, quo, pwr, rad, comb;
  v1 = 25;
  v2 = 5;
  add = v1 + v2;
  sub = v1 - v2;
  prod = v1 * v2;
  quo = v1 / v2;
  pwr = v2 ^ 3;
  rad = RAIZ(v1);
  comb = v1 * (v2 + 2);
  Print("add=", add, ",sub=", sub, ",prod=", prod, ",quo=", quo, ",pwr=", pwr, ",rad=", rad, ",comb=", comb)
}
"""

_SINTA_CTRL_2 = """\
// Conditionals, boolean logic (and/or/not), and decimal real constants
Program condLogic {
  var money, control, neg;
  money = 0;
  control = 0;
  neg = -10;
  if [money == 0 or not[control <> 0]]{
    money = money + (100.50 * 2.5);
    Print("bal=", money);
    control = 1
  };
  if [control == 1 and neg < 0]{
    Print("double=", money * 2, ",neg=", neg)
  } else {
    Print("unreachable")
  }
}
"""

_SINTA_CTRL_3 = """\
// While loop with nested conditional and semicolon separators
Program loopAccum {
  var i, total;
  i = 1;
  total = 0;
  while [i <= 6 and not[i == 99]]{
    if [i <> 4]{
      total = total + i ^ 2
    } else {
      total = total + 100
    };
    i = i + 1
  };
  Print("total=", total)
}
"""

_SINTA_CTRL_4 = """\
// Nested bracket conditions and hypotenuse via RAIZ
Program pythag {
  var a, b, hyp;
  a = 9;
  b = 12;
  hyp = RAIZ(a ^ 2 + b ^ 2);
  if [[a < b or a == 0] and hyp == 15]{
    Print("hyp=", hyp)
  } else {
    Print("bad")
  };
  Print("done")
}
"""


SPECS = {
    'sinta85021': (
        'Interpreter-sintaxiscript',
        'Sintaxiscript imperative real-number scripting language (Program/var/if-else/while/RAIZ/Print/Read) / CPython WASI',
        'https://github.com/Joadevy/Interpreter-sintaxiscript',
        [
            (_SINTA_CTRL_1, 'add=30,sub=20,prod=125,quo=5,pwr=125,rad=5,comb=175\n'),
            (_SINTA_CTRL_2, 'bal=251.25\ndouble=502.5,neg=-10\n'),
            (_SINTA_CTRL_3, 'total=175\n'),
            (_SINTA_CTRL_4, 'hyp=15\ndone\n'),
        ],
        [
            'Program bad1 { var x; x = y + 1; Print(x) }\n',
            'Program bad2 { var x x = 1; Print(x) }\n',
            'Program bad3 { var x; x = 1 / 0; Print(x) }\n',
            'Program bad4 { var x; x = RAIZ(-4); Print(x) }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85021a.py', k], tests, ref)
