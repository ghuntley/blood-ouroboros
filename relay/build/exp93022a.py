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


def _escape_cyborgpl_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif c == '\r':
            out.append('\\r')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control byte {o} in CyborgPL string literal')
        else:
            out.append(c)
    return ''.join(out)


def emit_cyborgpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CyborgPL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'START\n'
        'print*"'
        + _escape_cyborgpl_str(left)
        + D
        + _escape_cyborgpl_str(right)
        + '"*;\n'
        'END\n'
    )
    return _make_source(raw, prog, 'cyborgpl93022')


wrap = {
    'cyborgpl93022': emit_cyborgpl,
}


_CYBORG_CTRL_1 = """\
# Single-line comment
#3
This line is skipped by #3
And this line is skipped too
func 'fib'*'n': int* -> int {
    if (ref:var:int 'n') <= (1) {
        return (ref:var:int 'n');
    }
    return >> 'fib'*(ref:var:int 'n') - (1)* + ref:func 'fib'*(ref:var:int 'n') - (2)*;
}

START
    var:int 'limit' = (1,000,000);
    var:int[precision:16] 'small' = (5)!;
    var:int 'f7' = >> 'fib'*(7)*;
    var:int 'quot' = (-17) / (5);
    print*"fib7=" (ref:var:int 'f7') "|5!=" (ref:var:int[precision:16] 'small') "|q=" (ref:var:int 'quot') "|lim=" (ref:var:int 'limit')*;
END
"""

_CYBORG_CTRL_2 = """\
START
    var:num 'first' = (5);
    var:num[precision:32] 'second' = (2.5);
    var:numw 'pop' = '1.5 million';
    var:bignum 'pi' = ("3.14159265358979323846264338327950288419716939937510");
    var:bigint 'tower' = (2) xxx (3);
    var:str 'label' = ("sum=") stch ((ref:var:num 'first') + (ref:var:num[precision:32] 'second'));
    print*(ref:var:str 'label') "|pop=" (ref:var:numw 'pop') "|pi=" (ref:var:bignum 'pi') "|t=" (ref:var:bigint 'tower')*;
END
"""

_CYBORG_CTRL_3 = """\
START
    var:int 'x' = (10);
    var:str 'x' = ("alpha");
    var:bool 'x' = (true);
    var:array:int 'arr' = {(10), (20), (30)};
    ref:var:array:int 'arr'*(2)* = (99);
    append*ref:var:array:int 'arr', (40)*;
    if (not (false)) && ((ref:var:int 'x') not= (5)) {
        var:int 'x' = (77);
        print*"inner=" (ref:var:int 'x') "|s=" (ref:var:str 'x') "|b=" (ref:var:bool 'x')*;
    }
    var:int 'sum' = (0);
    var:int 'i' = (1);
    while (ref:var:int 'i') <= (4) {
        ref:var:int 'sum' = (ref:var:int 'sum') + (ref:var:array:int 'arr'*(ref:var:int 'i')*);
        ref:var:int 'i' = (ref:var:int 'i') + (1);
    }
    print*"outer=" (ref:var:int 'x') "|len=" (length*ref:var:array:int 'arr'*) "|sum=" (ref:var:int 'sum')*;
END
"""

_CYBORG_CTRL_4 = r"""func 'wrap_tag'*'tag': str, 'body': file* -> str {
    return ("<") stch (ref:var:str 'tag') stch (">") stch (ref:var:file 'body') stch ("</") stch (ref:var:str 'tag') stch (">");
}

START
    var:file 'out_path' = ("/mem/demo.txt");
    var:str 'msg' = ("line1\n\t\"quoted\"\\end");
    overwrite*(ref:var:str 'msg')* [to*(ref:var:file 'out_path')*];
    var:str 'tagged' = >> 'wrap_tag'*("b"), (ref:var:file 'out_path')*;
    print*"tag=" (ref:var:str 'tagged') "|pow=" ((2) xx (3) xx (2))*;
    read*(ref:var:file 'out_path')*;
    print*"|done"*;
END
"""


SPECS = {
    'cyborgpl93022': (
        'CyborgPL-legacy',
        'CyborgPL statically-typed compiled language (START..END, #/#N comments, var:TYPE/ref:var:TYPE same-name-different-type, parenthesized value rule, func/>> calls, if/else/while lexical scopes, x/xx/xxx/!/not/not=/stch, num/numw/bignum/int/bigint/str/bool/file/1-indexed array:TYPE, print*...*;) / CPython WASI',
        'https://github.com/Artificial-IntelligenceAI/CyborgPL-legacy',
        [
            (
                _CYBORG_CTRL_1,
                'fib7=13|5!=120|q=-3|lim=1000000\n',
            ),
            (
                _CYBORG_CTRL_2,
                'sum=7.5|pop=1500000|pi=3.1415926535897932384626433832795028841971693993751|t=16\n',
            ),
            (
                _CYBORG_CTRL_3,
                'inner=77|s=alpha|b=true\nouter=10|len=4|sum=179\n',
            ),
            (
                _CYBORG_CTRL_4,
                'tag=<b>/mem/demo.txt</b>|pow=512\nline1\n\t"quoted"\\end|done\n',
            ),
        ],
        [
            'START\n    var:int \'x\' = 5;\nEND\n',
            'START\n    var:int \'x\' = (5.5);\nEND\n',
            'START\n    var:int[precision:8] \'x\' = (200);\nEND\n',
            'START\n    var:array:int \'a\' = {(1), (2)};\n    print*(ref:var:array:int \'a\'*(3)*)*;\nEND\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93022a.py', k], tests, ref)
