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


def emit_jasu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Jasu wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jasu89019')


def emit_yapl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('yet-another-programming-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'yapl89019')


wrap = {
    'jasu89019': emit_jasu,
    'yapl89019': emit_yapl,
}


_JASU_CTRL_1 = """\
// README function + conditional + return example
define[greet(person)]{
    write("Hello " + person);
    #return("Done");
}

var name = "Alice";
var response = greet(name);
write(response);

if(name == "Alice"){
    write("Hello Alice");
}
elif(name == "Bob"){
    write("Hi Bob");
}
else{
    write("Hello stranger");
}
"""

_JASU_CTRL_2 = """\
var count = 0;
while(count < 5){
    write(count);
    count = count + 1;
    if(count == 3){
        #break();
    }
}
write("after:" + str(count), color=green);
"""

_JASU_CTRL_3 = """\
var text = "Hello world";
text = text.replace("world", "Jasu");
write(text[0:5]);
write(text);

define[fact(n)]{
    if(n <= 1){
        #return(1);
    }
    #return(n * fact(n - 1));
}
write(fact(6));
write(abs(-17));
"""

_JASU_CTRL_4 = """\
// Math + loop + nested elif
var idx = 1;
var acc = 0;
while(idx <= 4){
    if(idx % 2 == 0){
        acc = acc + idx * 10;
    }
    elif(idx == 1){
        acc = acc + 1;
    }
    else{
        acc = acc + 3;
    }
    idx = idx + 1;
}
write(acc);
write(int(cos(0)));
"""

_YAPL_CTRL_1 = """\
STRING a = "start";
INT b = 1;
DOUBLE c = 2.5;
BOOL d = FALSE;
CHAR ch = 'K';
STRING mystring = "theory" + "of" + "automata";
b++;
DOUBLE expr_c = 1.5+0.5+2;
PRINT(a, b, c, ch);
PRINT(mystring);
PRINT(expr_c);
PRINT(NOT TRUE == (NOT (NOT d)) AND (TRUE != 0));
"""

_YAPL_CTRL_2 = """\
INT x = 1;
INT y = -5;
INT z = 6;
DOUBLE det = y ^ 2 - 4 * x * z;
DOUBLE r1 = ( -y + det ^ (1/2)) / ( 2.0*x );
DOUBLE r2 = ( -y - det ^ (1/2)) / ( 2.0*x );
PRINT(det, r1, r2);
"""

_YAPL_CTRL_3 = """\
INT total = 0;
FOR(INT I = 0 : I < 3 : I++){
    FOR(INT J = 1 : J <= 2 : J++){
        INT prod = I * 10 + J;
        total = total + prod;
    }
    PRINT(I);
}
INT I = 99;
PRINT(total, I);
"""

_YAPL_CTRL_4 = """\
STRUCT MyBook {
    INT name;
    BOOL U;
};
STRUCT Prompt {
    STRING MESSAGE;
    INT ID;
};
MyBook N;
N.name <- 100*90;
N.U <- FALSE;
Prompt P;
P.MESSAGE <- "HELLO WORLD";
P.ID <- 42;
PRINT(N.name, N.U);
PRINT(P.MESSAGE, P.ID);
"""


SPECS = {
    'jasu89019': (
        'Jasu',
        'Jasu imperative scripting language (var, define[fn(args)]{...}, #return/#break, if/elif/else, while, string .replace/[s:e], write) / CPython WASI',
        'https://github.com/Chucny/Jasu',
        [
            (_JASU_CTRL_1, 'Hello Alice\nDone\nHello Alice\n'),
            (_JASU_CTRL_2, '0\n1\n2\nafter:3\n'),
            (_JASU_CTRL_3, 'Hello\nHello Jasu\n720\n17\n'),
            (_JASU_CTRL_4, '64\n1\n'),
        ],
        [
            'missing = 10;\nwrite(missing);\n',
            '#break();\n',
            'var x = 10 / 0;\nwrite(x);\n',
        ],
    ),
    'yapl89019': (
        'yet-another-programming-language',
        'Yet Another Programming Language (static INT/DOUBLE/CHAR/STRING/BOOL, + - * / ^ % ++ --, NOT/AND/OR, scoped FOR(init:cond:step), STRUCT with <-, PRINT) / CPython WASI',
        'https://github.com/Taimoor0217/yet-another-programming-language',
        [
            (_YAPL_CTRL_1, 'start 2 2.5 K\ntheoryofautomata\n4.0\nTRUE\n'),
            (_YAPL_CTRL_2, '1.0 3.0 2.0\n'),
            (_YAPL_CTRL_3, '0\n1\n2\n69 99\n'),
            (_YAPL_CTRL_4, '9000 FALSE\nHELLO WORLD 42\n'),
        ],
        [
            'INT x = "bad";\nPRINT(x);\n',
            'INT x = 1;\nINT x = 2;\nPRINT(x);\n',
            'INT z = 5 / 0;\nPRINT(z);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89019a.py', k], tests, ref)
