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


def emit_jdollarshell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Jdollarshell wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '<Jshell>\n'
        '<PACK> Main\n'
        '<%\n'
        '<CLASS> Program {\n'
        'public void main() {\n'
        '<PRINTLN>("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
        '}\n'
        '%>\n'
        '?>\n'
    )
    return _make_source(raw, prog, 'jdollarshell83013')


wrap = {
    'jdollarshell83013': emit_jdollarshell,
}


# --- Positive controls & negative checks ---

_JDS_CTRL_1 = """\
<Jshell>
<PACK> MyP
{
    <CLASS> Programs
    {
        public void main()
        {
            <Str> s="dsdds";
            // pointer {*} pointer name (l) Pointers ( variablevalue)
            {*} l Pointers (s);
            // add s value to Pointer l
            l.add(s);
            l.add("tail");
            for (int i = 0; i NOT= l.size(); i = i + 1)
            {
                <OBJECT> obj=l.GETKEY(i);
                <PRINTLN>(obj);
            }
        }
    }
%>
?>
"""

_JDS_CTRL_2 = """\
<Jshell>
<USE> CUTIL;
<PACK> HierachialTree
<%
    <CLASS> roots
    {
        public void main()
        {
            Bag tree <NEW> Bag();
            Bag Member <NEW> Bag();
            Member.PUT("A","CLASS5");
            Member.PUT("B","CLASS5");
            Member.PUT("C","CLASS5");
            Member.PUT("D","CLASS5");
            Member.PUT("CLASS6","CLASS6");
            Bag slibings <NEW> Bag();
            slibings.PUT("A","s1");
            slibings.PUT("A","s2");
            slibings.PUT("B","s11");
            slibings.PUT("B","s21");
            slibings.PUT("C","s12");
            slibings.PUT("C","s22");
            Bag activity <NEW> Bag();
            activity.PUT("s1","cricket");
            activity.PUT("s2","read");
            activity.PUT("s21","swim");
            activity.PUT("s12","swim");
            tree.PUT(1,Member);
            tree.PUT(2,slibings);
            tree.PUT(3,activity);
            activity.remove("s1","cricket");
            tree.remove(3,activity);
            tree.PUT(3,activity);
            <PRINTLN>("output="+tree.containsValue(Member));
            <PRINTLN>("outputTree="+tree);
        }
    }
%>
?>
"""

_JDS_CTRL_3 = """\
<JSHELL>
<USE> CUTIL;
<USE> CDollar.Core;
<PACK> MathLoop
<%
    <CLASS> Calc
    {
        public void main()
        {
            int a = 48;
            int b = 18;
            while (b NOT= 0)
            {
                int q = a / b;
                int r = a - q * b;
                a = b;
                b = r;
            }
            int sum = 0;
            for (int k = 1; k <= 5; k = k + 1)
            {
                if (k % 2 == 0)
                {
                    sum = sum + k * 10;
                }
                else
                {
                    sum = sum + k;
                }
            }
            <PRINTLN>("gcd=" + a + ",sum=" + sum);
        }
    }
%>
?>
"""

_JDS_CTRL_4 = """\
<Jshell>
<PACK> BagOps
{
    <CLASS> Check
    {
        public void main()
        {
            Bag box <NEW> Bag();
            box.PUT("nums", 10);
            box.PUT("nums", 20);
            box.PUT("tag", "ok");
            <PRINTLN>("has20=" + box.containsValue(20) + ",keys=" + box.size());
            box.remove("nums", 10);
            box.remove("nums", 20);
            <PRINTLN>("has20=" + box.containsValue(20) + ",keys=" + box.size());
        }
    }
%>
?>
"""


SPECS = {
    'jdollarshell83013': (
        'Jdollarshell',
        'J$Shell OOP/imperative scripting language (<JSHELL>/<USE>/<PACK>/<CLASS>/<Str>/<OBJECT>/Bag <NEW> Bag()/{*} Pointers/for-NOT=/<PRINTLN>) / CPython WASI',
        'https://github.com/jemin555/Jdollarshell',
        [
            (_JDS_CTRL_1, 'dsdds\ndsdds\ntail\n'),
            (
                _JDS_CTRL_2,
                'output=True\n'
                'outputTree={1=[{A=[CLASS5], B=[CLASS5], C=[CLASS5], D=[CLASS5], CLASS6=[CLASS6]}], '
                '2=[{A=[s1, s2], B=[s11, s21], C=[s12, s22]}], '
                '3=[{s2=[read], s21=[swim], s12=[swim]}]}\n',
            ),
            (_JDS_CTRL_3, 'gcd=6,sum=69\n'),
            (_JDS_CTRL_4, 'has20=True,keys=2\nhas20=False,keys=1\n'),
        ],
        [
            '<Jshell>\n<PACK> Bad\n<%\n<CLASS> C { public void main() { <PRINTLN>("no_end"); }\n%>\n',
            '<Jshell>\n<PACK> Bad\n<%\n<CLASS> C { public void main() { <PRINTLN>(missing_var); }\n%>\n?>\n',
            '<Jshell>\n<PACK> Bad\n<%\n<CLASS> C { public void main() { int x = "wrong"; <PRINTLN>(x); }\n%>\n?>\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83013a.py', k], tests, ref)
