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


def emit_xemmai(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'system = Module("system"\n'
        'system.out.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    )
    return _make_source(raw, prog, 'xemmai83021')


def emit_jstar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '<JSTAR>\n'
        '<LOGIC>\n'
        'class Main {\n'
        '    public void main() {\n'
        '        JSTAR.Writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
        '</LOGIC>\n'
        '</JSTAR>\n'
    )
    return _make_source(raw, prog, 'jstar83021')


wrap = {
    'xemmai83021': emit_xemmai,
    'jstar83021': emit_jstar,
}


# --- Positive controls & negative checks ---

_XEMMAI_CTRL_1 = """\
system = Module("system"
print = system.out.write_line

hanoi = @(towers, move)
    step = @(height, from, via, to)
        height > 1 && step(height - 1, from, to, via
        move(from, to
        height > 1 && step(height - 1, via, from, to
    step(towers[0].size(), towers[0], towers[1], towers[2]

towers = '(
    [1, 2, 3
    [
    [
print(towers
hanoi(towers, @(from, to)
    to.unshift(from.shift(
    print(towers
"""

_XEMMAI_CTRL_2 = """\
system = Module("system"
print = system.out.write_line

fact = @(n)
    if (n <= 1)
        return 1
    n * fact(n - 1

fib = @(n)
    if (n < 2)
        return n
    fib(n - 1) + fib(n - 2

print("fact5=" + String(fact(5)) + ",fib7=" + String(fib(7)
"""

_XEMMAI_CTRL_3 = """\
system = Module("system"
print = system.out.write_line

xs = [10, 20, 30
xs.push(40
first = xs.shift(
last = xs.pop(
print(String(first) + ":" + String(last) + ":" + String(xs.size())
"""

_XEMMAI_CTRL_4 = """\
system = Module("system"
i = 1
sum = 0
while (i <= 5)
    sum = sum + i
    i = i + 1
system.out.write("sum=" + String(sum) + "\\n"
"""

_JSTAR_CTRL_1 = """\
<JSTAR>
<LOGIC>
class LList
{
    private LList nextNode = null;
    private String datum = null;

    public LList(String datum)
    {
        <SUPER>();
        <IS>.datum = datum;
    }

    public void add(String datum)
    {
        if (nextNode NOT= null)
        {
            nextNode.add(datum);
            return;
        }
        nextNode = <NEW> LList(datum);
    }

    public <Str> get(int i)
    {
        if (i == 0)
            return datum;
        return nextNode.get(i - 1);
    }

    public int size()
    {
        if (nextNode == null)
            return 1;
        return nextNode.size() + 1;
    }

    public void main() throws <EXE>
    {
        LList list = <NEW> LList("0 computer");
        list.add("1 mouse");
        list.add("2 cpu");
        for (int i = 0; i NOT= list.size(); i = i + 1)
        {
            JSTAR.Writeln(list.get(i));
            JSTAR.Writeln("\\n");
        }
    }
}
</LOGIC>
</JSTAR>
"""

_JSTAR_CTRL_2 = """\
<JSTAR>
<LOGIC>
class Demo {
    Shared int s3;
    public Shared void operator *(int s1, int s2) {
        s3 = s1 * s2;
        JSTAR.Writeln("" + s3);
    }
    public void main() {
        operator *(10, 10);
        operator *(20, 30);
        <STACK> s = <NEW> <STACK>();
        s.<PUSH>(100);
        s.<PUSH>(2000);
        s.<POP>;
        JSTAR.Writeln("" + s);
        <PRIORITYQUEUE> q = <NEW> <PRIORITYQUEUE>();
        q.add(1000);
        q.add(544);
        q.add(66);
        q.add(667888);
        JSTAR.Writeln("" + q);
    }
}
</LOGIC>
</JSTAR>
"""

_JSTAR_CTRL_3 = """\
<JSTAR>
<LOGIC>
class ArrayOps {
    public void main() throws <EXE> {
        int a[] <Array> int[6];
        <AList> ar = <NEW> <AList>();
        for (int i = 5; i >= 0; i = i - 1) {
            a[i] = i * 2;
            ar.add(i);
        }
        <A>.<SORT>(a);
        int idx = <A>.<BinarySearch>(a, 6);
        int miss = <A>.<BinarySearch>(a, -5);
        JSTAR.Writeln("idx=" + idx + ",miss=" + miss + ",sz=" + ar.size() + "\\n");
    }
}
</LOGIC>
</JSTAR>
"""

_JSTAR_CTRL_4 = """\
<JSTAR7>
<USE> <CDOLLARS>.util;
<PACK> Program5 {
    <CLASS> Prog {
        public void main() {
            int acc = 0;
            int k = 1;
            while (k <= 4) {
                acc = acc + k * k;
                k = k + 1;
            }
            <TRY> {
                int bad = 1 / 0;
                <PRINTLN>(bad);
            } <CATCH>(<EXE> e) {
                <PRINTLN>("sum=" + acc);
            }
        }
    }
}
</JSTAR7>
"""


SPECS = {
    'xemmai83021': (
        'xemmai',
        "xemmai dynamic off-side indentation language (@(...) lambdas, omitted closing delimiters, Module('system'), '(...) tuples, lists) / CPython WASI",
        'https://github.com/shin1m/xemmai',
        [
            (
                _XEMMAI_CTRL_1,
                "'([1, 2, 3], [], [])\n"
                "'([2, 3], [], [1])\n"
                "'([3], [2], [1])\n"
                "'([3], [1, 2], [])\n"
                "'([], [1, 2], [3])\n"
                "'([1], [2], [3])\n"
                "'([1], [], [2, 3])\n"
                "'([], [], [1, 2, 3])\n",
            ),
            (_XEMMAI_CTRL_2, 'fact5=120,fib7=13\n'),
            (_XEMMAI_CTRL_3, '10:40:2\n'),
            (_XEMMAI_CTRL_4, 'sum=15\n'),
        ],
        [
            'm = Module("nonexistent_module")\n',
            'x = 1 + "oops"\n',
            'system = Module("system")\nsystem.out.write_line(missing_name)\n',
        ],
    ),
    'jstar83021': (
        'JSTAR',
        "JSTAR (jemin555) XML-tagged OOP/web language (<JSTAR><LOGIC>, classes, <NEW>, <IS>, <AList>, <STACK>, <PRIORITYQUEUE>, JSTAR.Writeln) / CPython WASI",
        'https://github.com/jemin555/JSTAR',
        [
            (_JSTAR_CTRL_1, '0 computer\n1 mouse\n2 cpu\n'),
            (_JSTAR_CTRL_2, '100600[100][66, 1000, 544, 667888]'),
            (_JSTAR_CTRL_3, 'idx=3,miss=-1,sz=6\n'),
            (_JSTAR_CTRL_4, 'sum=30\n'),
        ],
        [
            'class MissingTags { public void main() { JSTAR.Writeln("nope"); } }\n',
            '<JSTAR><LOGIC>class NoMain { public int helper() { return 1; } }</LOGIC></JSTAR>\n',
            '<JSTAR><LOGIC>class BadVar { public void main() { JSTAR.Writeln(undef_var); } }</LOGIC></JSTAR>\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83021a.py', k], tests, ref)
