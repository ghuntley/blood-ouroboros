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


def _escape_ivvbs_tmpl(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '`':
            out.append('\\`')
        elif c == '$':
            out.append('\\$')
        elif c == '\n':
            out.append('\\n')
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


def emit_ivvbscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ivvbscript print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '.`' + _escape_ivvbs_tmpl(left) + D + _escape_ivvbs_tmpl(right) + '`;\n'
    return _make_source(raw, prog, 'ivvbs87037')


wrap = {
    'ivvbs87037': emit_ivvbscript,
}


# --- Positive controls & negative checks ---

_IVVBS_CTRL_1 = """\
' Declarations, multi-assign, arithmetic, concat, and template literal escapes;
@c
> a, b, noun, msg;
= a, b : 7, 4;
noun = "fox";
msg = `a+b=${a + b} a*b=${a * b} "quoted" \\$ \\` \\\\ ${noun}`;
."sum=" & (a + b);
.msg;
"""

_IVVBS_CTRL_2 = """\
' Conditionals, modulo, logical ops, and loop;
> i, out;
i = 1;
out = "";
[
    ? i > 15:
        \\
    ?;
    ? i % 3 = 0 && i % 5 = 0:
        &out: "FB";
    :? i % 3 = 0:
        &out: "F";
    :? i % 5 = 0:
        &out: "B";
    :
        &out: "" & i;
    ?;
    ? i < 15:
        &out: ",";
    ?;
    +i;
]
.out;
"""

_IVVBS_CTRL_3 = """\
' Functions, recursion, early return, and all prefix compound operators;
> fact(n)
    ? n <= 1:
        < 1;
    ?;
< n * fact(n - 1);

> num, txt;
num = 7;
+num: 4;
-num: 3;
*num: 4;
/num: 8;
+num;
-num;
*num;
/num;

txt = "hi";
&txt: "!";
&txt;
&txt: "end";
.`fact(5)=${fact(5)} num=${num}`;
.txt;
"""

_IVVBS_CTRL_4 = """\
' Explicit mode (@e), arrays, resize (>>), element assignment, and exit (!);
@e
> arr, k;
arr = array("apple", "orange");
.arr;
>> arr(2);
arr(2) = "banana";
.arr;
k = "done";
!k;
."unreachable";
"""


SPECS = {
    'ivvbs87037': (
        'ivvbscript',
        'IonVop VBScript-transpiled language (> decl/fn, . print, ?/:?/:?; if, [..\\] loop, +v:/-v:/*v://v:/&v: prefix ops, >> array resize, `...${expr}` templates, \'...; comments, ! exit, @e/@c) / CPython WASI',
        'https://github.com/ionvop/ivvbscript',
        [
            (_IVVBS_CTRL_1, 'sum=11\na+b=11 a*b=28 "quoted" $ ` \\ fox\n'),
            (_IVVBS_CTRL_2, '1,2,F,4,B,F,7,8,F,B,11,F,13,14,FB\n'),
            (_IVVBS_CTRL_3, 'fact(5)=120 num=4\nhi!\nend\n'),
            (_IVVBS_CTRL_4, 'apple, orange,\napple, orange, banana,\ndone\n'),
        ],
        [
            '.`unterminated template;\n',
            '@e\nundeclared_x = 5;\n.undeclared_x;\n',
            '\\\n',
            '.10 / 0;\n',
            '? 1 = 1:\n    ."missing close";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87037a.py', k], tests, ref)
