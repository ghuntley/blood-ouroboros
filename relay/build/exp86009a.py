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


def emit_qweil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Qweil wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'log("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'qweil86009')


def emit_makers(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\r' in raw:
        raise ValueError('Makers wrapper does not support raw CR')
    lines = raw.split('\n')
    stmts = []
    if raw.endswith('\n'):
        for part in lines[:-1]:
            stmts.append("    likhline('" + part.replace("'", "''") + "');")
    else:
        for part in lines[:-1]:
            stmts.append("    likhline('" + part.replace("'", "''") + "');")
        if lines[-1]:
            stmts.append("    likho('" + lines[-1].replace("'", "''") + "');")
    prog = 'Abjohyahih Wrap;\nshuruyahase\n' + '\n'.join(stmts) + '\nkhatamhogyatatabyebye.\n'
    return _make_source(raw, prog, 'makers86009')


wrap = {
    'qweil86009': emit_qweil,
    'makers86009': emit_makers,
}


# --- Positive controls & negative checks ---

_QWEIL_CTRL_1 = """\
# Conditional statements and variables
x = 10
if x > 5 then
    log("x is greater than 5")
end
if (x < 5) then
    log("unexpected")
end
log("done:" + str(x))
"""

_QWEIL_CTRL_2 = """\
# Loops: for and while
sum_for = 0
for i in range(5) do
    sum_for = sum_for + i
end
x = 0
acc = 1
while x < 4 do
    acc = acc * (x + 1)
    x = x + 1
end
log("for=" + str(sum_for) + ",while=" + str(acc))
"""

_QWEIL_CTRL_3 = """\
# Functions, global variables, and classes
total = 0

func add_to_total(val) do
    global total
    total = total + val
end

class Person do
    func __init__(self, name) do
        self.name = name
    end

    func greet(self) do
        log("Hello, " + self.name)
    end
end

person = Person("Alice")
person.greet()
add_to_total(7)
add_to_total(5)
log("total=" + str(total))
"""

_QWEIL_CTRL_4 = """\
# Exception handling (try / except / finally)
func risky_operation() do
    x = 1 // 0
end

try
    risky_operation()
except Exception as e do
    log("caught:" + str(e))
end
finally do
    log("cleanup")
end
"""

_MAKERS_CTRL_1 = """\
Abjohyahih Main;
    var a, b : inthye;
shuruyahase
    a := 12;
    agarhomie a = 1 fir
        shuruyahase
            likhline('branch 1');
        khatamhogyatatabyebye
    varna agarhomie a = 2 fir
        shuruyahase
            likhline('branch 2');
        khatamhogyatatabyebye
    varna
        agarhomie a = 12 fir
            likho('It is 12!')
        varna
            likho('other');
khatamhogyatatabyebye.
"""

_MAKERS_CTRL_2 = """\
Abjohyahih ArithCmp;
    var x, y, q : inthye;
        r : realhye;
        ok : boolean;
shuruyahase
    x := 17;
    y := 5;
    q := x divcrow y;
    r := x / 2;
    ok := sahih;
    agarhomie ok fir
        shuruyahase
            agarhomie (x <> y) fir
                likhline('q=', q, ';r=', r);
        khatamhogyatatabyebye
    varna
        likhline('skip');
khatamhogyatatabyebye.
"""

_MAKERS_CTRL_3 = """\
Abjohyahih ElseChain;
    var score : inthye;
        flag : boolean;
shuruyahase
    score := 85;
    flag := galtbaat;
    agarhomie score >= 90 fir
        likhline('A')
    varna agarhomie score >= 80 fir
        shuruyahase
            likho('B:');
            agarhomie flag fir
                likhline('honors')
            varna
                likhline('standard');
        khatamhogyatatabyebye
    varna
        likhline('C');
khatamhogyatatabyebye.
"""

_MAKERS_CTRL_4 = """\
Abjohyahih NestedProc;
    var total : inthye;
    yealagblockh Accum(n : inthye);
        var step : inthye;
        yealagblockh Emit(v : inthye);
        shuruyahase
            likho(v, ':');
        khatamhogyatatabyebye;
    shuruyahase
        agarhomie n > 0 fir
            shuruyahase
                step := n * 2;
                total := total + step;
                Emit(step);
                Accum(n - 1);
            khatamhogyatatabyebye;
    khatamhogyatatabyebye;
shuruyahase
    total := 0;
    Accum(3);
    likhline('sum=', total);
khatamhogyatatabyebye.
"""


SPECS = {
    'qweil86009': (
        'Qweil-programming-language',
        'Qweil Python-compiling language (log, if..then..end, for/while..do..end, func, class, try..except..finally, global) / CPython WASI',
        'https://github.com/oXo23/Qweil-programming-language',
        [
            (_QWEIL_CTRL_1, 'x is greater than 5\ndone:10\n'),
            (_QWEIL_CTRL_2, 'for=10,while=24\n'),
            (_QWEIL_CTRL_3, 'Hello, Alice\ntotal=12\n'),
            (_QWEIL_CTRL_4, 'caught:integer division or modulo by zero\ncleanup\n'),
        ],
        [
            'if x > 5:\n    log("python_syntax_rejected")\n',
            'x = 1\nif x > 0 then\n    log(x)\n',
            'log(undefined_variable)\n',
        ],
    ),
    'makers86009': (
        'Makers',
        'EZPZ Hinglish-keyword Pascal-inspired imperative language (Abjohyahih, var/inthye/realhye/boolean, divcrow, agarhomie/fir/varna, yealagblockh, likho/likhline) / CPython WASI',
        'https://github.com/corrosivelogic/Makers',
        [
            (_MAKERS_CTRL_1, 'It is 12!'),
            (_MAKERS_CTRL_2, 'q=3;r=8.5\n'),
            (_MAKERS_CTRL_3, 'B:standard\n'),
            (_MAKERS_CTRL_4, '6:4:2:sum=12\n'),
        ],
        [
            'Abjohyahih Bad;\nvar a : inthye;\nshuruyahase\n    a := \'not_an_int\';\nkhatamhogyatatabyebye.\n',
            'Abjohyahih Bad;\nshuruyahase\n    undeclared := 1;\nkhatamhogyatatabyebye.\n',
            'Abjohyahih Bad;\nshuruyahase\n    likhline(\'missing_end\');\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86009a.py', k], tests, ref)
