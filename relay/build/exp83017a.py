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


def emit_dotweb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DOTWEB7.0 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '<CHDollar>\n'
        '<PACK> M {\n'
        '<CLASS> P {\n'
        'public FLOAT CHDollar-MAIN() {\n'
        '<PRINTLN>("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
        '}\n'
        '}\n'
        '?>\n'
    )
    return _make_source(raw, prog, 'dotweb83017')


def emit_csq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Csq wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main:\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        'endmain\n'
    )
    return _make_source(raw, prog, 'csq83017')


def emit_simon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('simon wrapper requires trailing LF')
    if '\r' in raw:
        raise ValueError('simon wrapper cannot encode CR')
    lines = raw[:-1].split('\n')
    prog = '\n'.join('simon says ' + ln for ln in lines) + '\n'
    return _make_source(raw, prog, 'simon83017')


wrap = {
    'dotweb83017': emit_dotweb,
    'csq83017': emit_csq,
    'simon83017': emit_simon,
}


# --- Positive controls & negative checks ---

_DOTWEB_CTRL_1 = """\
<CHDollar>
<PACK> MyP
<%
    <CLASS> Programs
    {
        public FLOAT CHDollar-MAIN()
        {
            Bag b <NEW> Bag();
            b.PUT(1, 34);
            b.PUT(2, 444);
            <PRINTLN>("has444=" + b.containsValue(444));
            <PRINTLN>("bag=" + b);
        }
    }
%>
?>
"""

_DOTWEB_CTRL_2 = """\
<CHSAUCER>
@Remote
<PACK> Demo
{
    <CLASS> MyArray
    {
        public int fib(int n)
        {
            if (n <= 1) { return n; }
            return fib(n - 1) + fib(n - 2);
        }

        public void main()
        {
            int[] n = new int[5];
            for (int i = 0; i < 5; i++)
            {
                n[i] = fib(i + 4);
            }
            for (int v in n)
            {
                <PRINTLN>("v=" + v);
            }
        }
    }
}
</CHSAUCER>
"""

_DOTWEB_CTRL_3 = """\
<CHDollar>
<PACK> Loops
<%
    <CLASS> Runner
    {
        public FLOAT CHDollar-MAIN()
        {
            int s = 0;
            int k = 1;
            do
            {
                if (k == 3) { k = k + 1; continue; }
                s = s + k;
                k = k + 1;
            } while (k <= 5);
            <Str> tag = s > 10 ? "big" : "small";
            <PRINTLN>(tag + ":" + s);
        }
    }
%>
?>
"""

_DOTWEB_CTRL_4 = """\
<CHDollar>
<PACK> Coll
{
    <CLASS> Switcher
    {
        public FLOAT CHDollar-MAIN()
        {
            <AList> ar <NEW> <AList>();
            ar.add(0, 100);
            ar.add(1, 200);
            int code = 2;
            switch (code)
            {
                case 1:
                    <PRINTLN>("one");
                    break;
                case 2:
                    <PRINTLN>("two:" + ar.get(1));
                    break;
                default:
                    <PRINTLN>("other");
            }
        }
    }
}
?>
"""

_CSQ_CTRL_1 = """\
def factorial(n):
    when n <= 1 then
        return 1
    else
        return n * factorial(n - 1)
    endhere
endhere

main:
    print("fact5=", factorial(5));
endmain
"""

_CSQ_CTRL_2 = """\
main:
    array<int> ar;
    ar.add(2, 4, 5, 6);
    print("sum=", ar.sum());
    int total = 0;
    forR(i, 1, i <= 4, 1):
        total = total + i;
    endhere
    print("total=", total);
endmain
"""

_CSQ_CTRL_3 = """\
func(double_it, x, x * 2)

main:
    var items = [10, 20, 30];
    int acc = 0;
    forE(v, items):
        acc = acc + double_it(v);
    endhere
    when acc > 100 so
        print("high", acc, Type(acc));
    elif acc == 100 so
        print("exact", acc);
    else
        print("low", acc);
    endhere
endmain
"""

_CSQ_CTRL_4 = """\
main:
    lam add3(a, b, c) _start_
        return a + b + c;
    _end_
    int x = 5;
    forAR(k, 3, k > 0, 1):
        x = x + k;
    endhere
    print(add3(x, 4, 1), Type(none));
endmain
"""

_SIMON_CTRL_1 = """\
simon declares simons skill is 100
simon declares simons cant do it is no
simon declares peanut butter sandwiches are great
simon says simons skill
simon says simons cant do it
simon says peanut butter sandwiches
"""

_SIMON_CTRL_2 = """\
simon declares base value is 4
simon declares variables are gr8 is 2
simon declares chained math is 10 minus 4 plus 10 divided by variables are gr8 multiplied by base value
simon says chained math
"""

_SIMON_CTRL_3 = """\
simon declares counter is 10
simon adds 15 to counter
simon multiplies counter with 2
simon subtracts 6 from counter
simon divides counter by 4
simon says counter
simon says hello world
"""

_SIMON_CTRL_4 = """\
simon declares flag one is yes
simon declares flag two is false
simon declares delta is 7
simon declares total is delta multiplied by 3 minus 5
simon says flag one
simon says flag two
simon says total
"""


SPECS = {
    'dotweb83017': (
        'DOTWEB7.0',
        'CHDollar/DOTWEB7.0 OOP language (<CHDollar>/<CHSAUCER>, <PACK>, <CLASS>, Bag/AList, loops, <PRINTLN>) / CPython WASI',
        'https://github.com/wilmix8/DOTWEB7.0',
        [
            (_DOTWEB_CTRL_1, 'has444=true\nbag={1=[34], 2=[444]}\n'),
            (_DOTWEB_CTRL_2, 'v=3\nv=5\nv=8\nv=13\nv=21\n'),
            (_DOTWEB_CTRL_3, 'big:12\n'),
            (_DOTWEB_CTRL_4, 'two:200\n'),
        ],
        [
            '<PACK> MissingEnvelope { <CLASS> A { public void main() { <PRINTLN>("x"); } } }\n',
            '<CHDollar>\n<PACK> M { <CLASS> P { public void main() { int x = 1 / 0; <PRINTLN>(x); } } }\n?>\n',
            '<CHDollar>\n<PACK> M { <CLASS> P { public void helper() { <PRINTLN>("no main"); } } }\n?>\n',
        ],
    ),
    'csq83017': (
        'Csq-Programming-Language',
        'Csq imperative/OOP language (main:/endmain, def/lam/func, when/elif/else, forR/forAR/forE, array<T>, print) / CPython WASI',
        'https://github.com/AniketKumar2500/Csq-Programming-Language',
        [
            (_CSQ_CTRL_1, 'fact5= 120\n'),
            (_CSQ_CTRL_2, 'sum= 17\ntotal= 10\n'),
            (_CSQ_CTRL_3, 'high 120 int\n'),
            (_CSQ_CTRL_4, '16 none\n'),
        ],
        [
            'def f(x):\n    return x\nendhere\n',
            'main:\n    print(undefined_var);\nendmain\n',
            'main:\n    int a = "not an int";\n    print(a);\nendmain\n',
        ],
    ),
    'simon83017': (
        'simon',
        'SIMONLANG natural-language-styled imperative language (simon declares/says/adds/subtracts/multiplies/divides) / CPython WASI',
        'https://github.com/silurt/simon',
        [
            (_SIMON_CTRL_1, '100\nfalse\ngreat\n'),
            (_SIMON_CTRL_2, '26\n'),
            (_SIMON_CTRL_3, '11\nhello world\n'),
            (_SIMON_CTRL_4, 'true\nfalse\n16\n'),
        ],
        [
            'not starting with simon\n',
            'simon declares x 10\n',
            'simon divides missing var by 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83017a.py', k], tests, ref)
