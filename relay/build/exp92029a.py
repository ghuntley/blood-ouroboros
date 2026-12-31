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


def emit_alana(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'show "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'alana92029')


wrap = {
    'alana92029': emit_alana,
}


_ALANA_CTRL_1 = """\
define func fact(num n) returning num;
    if n leorsame 1;
        return 1;
    end;
    return n times call fact(n - 1);
end;

define func classify(num x, num y) returning str;
    if x sameas 40 or y sameas 60;
        return "match";
    elseif x greaterthan 10 and not y lessthan 5;
        return "mid";
    else;
        return "other";
    end;
end;

define func compare(num y, decimal z) returning boolean;
    if y sameas z;
        return true;
    else;
        return false;
    end;
end;

define num a is 17;
define num b is 5;
showln call fact(5);
showln a divide b;
showln a mod b;
showln call classify(15, 10);
showln call compare(50, 50.0);
"""

_ALANA_CTRL_2 = """\
define num[] nums is [10, 20, 30];
push nums with 40;
push nums with 50;
pop nums;
showln length nums;
showln nums[3];

define num w is 0;
while w lessthan 5;
    redefine w is w + 1;
    if w sameas 2;
        continue;
    end;
    if w sameas 4;
        break;
    end;
    show parsestr(w) + ",";
end;
showln;

for(define num i is 0, i lessthan 3, redefine i is i + 1);
    show i;
end;
showln;

define str[] names is ["Ahsoka", "Yoda", "Kenobi"];
forevery(define str nm within names);
    show nm + ";";
end;
showln;
"""

_ALANA_CTRL_3 = """\
define abstract class Shape;
    public:
    define abstract func Area() returning decimal;
end;

define class Rect extends Shape;
    private:
    define decimal w is new;
    define decimal h is new;

    public:
    define constructor(decimal w, decimal h);
        redefine self.w is w;
        redefine self.h is h;
    end;

    define override func Area() returning decimal;
        return self.w times self.h;
    end;
end;

define class Square extends Rect;
    public:
    define constructor(decimal side);
        call parent(side, side);
    end;

    define override func Area() returning decimal;
        return call parent.Area();
    end;
end;

define Shape sq is newobj Square(4.5);
showln call sq.Area();
showln sq isa Shape;
showln sq isa Rect;
showln sq isa Square;
"""

_ALANA_CTRL_4 = """\
define str badParse is "Hello World!";
define num goodParse is 23;
define num parsing is new;
define boolean ok is new;

tryparsenum(badParse, parsing, ok);
showln ok;

tryparsenum(goodParse, parsing, ok);
showln ok;
showln parsing;

define schar ch is parseschar("Z");
define boolean flag is parseboolean("true");
define decimal dec is parsedecimal("3.5");
showln parsestr(ch) + "|" + parsestr(flag) + "|" + parsestr(dec);

try;
    showln "try_start";
    throw "boom";
catch err;
    showln "caught:" + parsestr(err);
finally;
    showln "cleanup";
end;

show "A\\tB\\n\\"C\\"\\\\D\\n";
"""


SPECS = {
    'alana92029': (
        'Alana',
        'Alana v2.0 imperative/OOP language (define/redefine/is, num/decimal/str/schar/boolean/any/arrays, show/showln, func/returning/call, if/elseif/else, while/for/forevery..within, times/divide/mod, sameas/lessthan/greaterthan/leorsame/grorsame/not/and/or/isa, parse*/tryparse*, class/extends/public/private/constructor/self/parent/override/abstract, try/catch/finally/throw) / CPython WASI',
        'https://github.com/Daegatoya/Alana',
        [
            (_ALANA_CTRL_1, '120\n3\n2\nmid\ntrue\n'),
            (_ALANA_CTRL_2, '4\n40\n1,3,\n012\nAhsoka;Yoda;Kenobi;\n'),
            (_ALANA_CTRL_3, '20.25\ntrue\ntrue\ntrue\n'),
            (_ALANA_CTRL_4, 'false\ntrue\n23\nZ|true|3.5\ntry_start\ncaught:boom\ncleanup\nA\tB\n"C"\\D\n'),
        ],
        [
            'define num x is "not_a_num";\n',
            'showln undefined_var;\n',
            'define class Box;\nprivate:\ndefine num secret is 7;\npublic:\ndefine constructor();\nend;\nend;\ndefine Box b is newobj Box();\nshowln b.secret;\n',
            'show "bad\\q";\n',
            'throw "uncaught";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'alana92029': ['/tools/exp92029a.py', '/tools/lang_alana.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92029a.py', k], tests, ref)
