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


def emit_ictl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('abhinu-dev_basic-ictl wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Program.Main {\n    Terminal.Echo("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'ictl90057')


wrap = {
    'ictl90057': emit_ictl,
}


_ICTL_CTRL_1 = """\
# Conditionals, math evaluation, and string concatenation
Program.Main {
    Variables.Score = Math.Eval(85 + 7 * 2)
    Program.If(Math.Compare(Variables.Score, ">", 90)) {
        Terminal.Echo("Grade: A")
        Program.If(Math.Compare(Variables.Score, "==", 99)) {
            Terminal.Echo("Near perfect: " + Variables.Score)
        }
    }
    Program.Else {
        Terminal.Echo("Below A")
    }
    Variables.Pow = Math.Eval(2 ^ 5)
    Terminal.Echo("2^5=" + Variables.Pow)
}
"""

_ICTL_CTRL_2 = """\
# Counted loop with Continue and ForeverLoop with BreakLoop
Program.Main {
    Variables.Sum = 0
    Program.Loop(6) {
        Program.If(Math.Compare(Variables.i, "==", 3)) {
            Program.Continue
        }
        Variables.Sum = Math.Eval(Variables.Sum + Variables.i)
    }
    Terminal.Echo("LoopSum=" + Variables.Sum)

    Variables.Counter = 0
    Program.ForeverLoop {
        Variables.Counter = Math.Eval(Variables.Counter + 1)
        Program.If(Math.Compare(Variables.Counter, ">=", 4)) {
            Program.BreakLoop
        }
    }
    Terminal.Echo("BrokenAt=" + Variables.Counter)
}
"""

_ICTL_CTRL_3 = """\
# Lists and Data conversion / comparison commands
Program.Main {
    Lists.Nums = [10, 20, 30]
    Lists.Push(Nums, 40)
    Variables.Popped = Lists.Pop(Nums)
    Variables.First = Lists.Get(Nums, 0)
    Variables.Len = Lists.Length(Nums)
    Terminal.Echo("Pop=" + Variables.Popped + ",First=" + Variables.First + ",Len=" + Variables.Len)

    Program.If(Lists.Contains(Nums, 20)) {
        Terminal.Echo("Has20=True")
    }

    Variables.A = Data.ToInt(3.9)
    Variables.B = Data.ToString(42)
    Terminal.Echo(Data.TypeOf(Variables.A) + ":" + Data.TypeOf(Variables.B))
    Terminal.Echo(Data.Compare(123, "123"))
    Terminal.Echo(Data.LooseCompare(123, "123"))
}
"""


SPECS = {
    'ictl90057': (
        'abhinu-dev_basic-ictl',
        'Abhinu.Dev Basic ICTL (Program.Main, Variables.*, Lists.*, Math.Eval/Compare, Program.If/Else/Loop/ForeverLoop, Data.*, Terminal.Echo) / CPython WASI',
        'https://github.com/IndianCoder3/abhinu-dev_basic-ictl',
        [
            (_ICTL_CTRL_1, 'Grade: A\nNear perfect: 99\n2^5=32\n'),
            (_ICTL_CTRL_2, 'LoopSum=18\nBrokenAt=4\n'),
            (_ICTL_CTRL_3, 'Pop=40,First=10,Len=3\nHas20=True\nint:str\nFalse\nTrue\n'),
            (
                emit_ictl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'Terminal.Echo("missing Program.Main")\n',
            'Program.Main {\n    Terminal.Echo(Variables.MissingVar)\n}\n',
            'Program.Main {\n    Variables.X = Math.Eval(10 / 0)\n    Terminal.Echo(Variables.X)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90057a.py', k], tests, ref)
