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


def emit_ronascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ronascript86053')


def _basilisk_push_str(s):
    if not s:
        return ['""']
    parts = []
    buf = []
    for ch in s:
        if ch in ('"', '\n'):
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append('\'"' if ch == '"' else 'n')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_basilisk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    chunks = []
    if left:
        chunks.extend(_basilisk_push_str(left))
    chunks.append('"' + D + '"')
    if right:
        chunks.extend(_basilisk_push_str(right))
    prog = chunks[0] + ''.join(c + 'c<' for c in chunks[1:]) + 'o'
    return _make_source(raw, prog, 'basiliskbeta86053')


wrap = {
    'ronascript86053': emit_ronascript,
    'basiliskbeta86053': emit_basilisk,
}


# --- Positive controls & negative checks ---

_RONA_CTRL_1 = """\
// OOP class, constructor, methods, arrays, and str_split/str_join
class Person is
begin
    var first_name: string = "";
    var middle_name: string = "";
    var last_name: string = "";
    var age: int = 0;

    routine construct(var full_name: string, var age: int): object
    begin
        var name_parts: array = str_split(full_name, " ");
        this->first_name = name_parts[0];
        this->middle_name = name_parts[1];
        this->last_name = name_parts[2];
        this->age = age;
        return this;
    end // routine construct

    routine GetNameLastFirst(): string
    begin
        return str_join([this->last_name, ", ", this->first_name, " ", this->middle_name]);
    end // routine GetNameLastFirst
end // class Person

var p: object = Person("John K Appleseed", 34);
print(p->GetNameLastFirst(), " age=", p->age, "\\n");
"""

_RONA_CTRL_2 = """\
// Recursion, conditionals, and integer arithmetic
routine fib(var n: int): int
begin
    if (n <= 1)
    begin
        return n;
    end
    else
    begin
        return fib(n - 1) + fib(n - 2);
    end
end

var i: int = 0;
var acc: int = 0;
while (i < 8)
begin
    acc = acc + fib(i);
    i = i + 1;
end
if (acc == 33 && (fib(7) % 5) == 3)
begin
    print("fib_sum=", acc, " fib7=", fib(7), "\\n");
end
else
begin
    print("bad\\n");
end
"""

_RONA_CTRL_3 = """\
// Array element mutation, loops, and internal method calls
class Counter is
begin
    var total: int = 0;

    routine construct(var start: int): object
    begin
        this->total = start;
        return this;
    end

    routine Bump(var step: int): int
    begin
        this->total = this->total + step;
        return this->total;
    end

    routine RunSteps(var steps: array): int
    begin
        var k: int = 0;
        while (k < len(steps))
        begin
            this->Bump(steps[k]);
            k = k + 1;
        end
        return this->total;
    end
end

var nums: array = [2, 4, 6, 8];
nums[2] = 10;
var c: object = Counter(5);
var res: int = c->RunSteps(nums);
print(str_join(nums, ":"), "->", res, "\\n");
"""

_RONA_CTRL_4 = """\
// Escapes, boolean operators, and nested classes
class Box is
begin
    var label: string = "";
    var active: bool = false;

    routine construct(var label: string, var active: bool): object
    begin
        this->label = label;
        this->active = active;
        return this;
    end
end

var b1: object = Box("alpha\\t\\"1\\"", true);
var b2: object = Box("beta", false);
if (b1->active && !b2->active)
begin
    print(b1->label, "|", b2->label, "\\n");
end
"""

_BASIL_CTRL_1 = '45+o\' o"Hello, World!"ono'

_BASIL_CTRL_2 = (
    '[2*]D'
    '7\\A'
    'ADo'
    '":"o'
    '9A>o'
    '9A<o'
    '7A=o'
    '0!o'
    '1?["yes"]["no"]o'
    '0?[D]["skip"]o'
    '"ok"3*o'
    'no'
)

_BASIL_CTRL_3 = (
    '5\\N'
    ':L'
    'No'
    'N(d\\N'
    'gL'
    'x'
    '"-"o'
    '"12+"eo'
    '"abracadabra""a"~o'
    '2"XY""hello"sio'
    '1"Z""hello"sro'
    '"world"2sgop'
    '"world""rl"spop'
    'xno'
)

_BASIL_CTRL_4 = (
    '9)3/o'
    '9)3%o'
    '25^o'
    '09-|o'
    '312$ao'
    'p2'
    '"a,b,c"","/'
    'c<c<o'
    '"34".6+o'
    '"xy"l,o'
    '61s"SKIP""KEEP"o'
    'n'
    '"END"'
)


SPECS = {
    'ronascript86053': (
        'RonaScript',
        'RonaScript Ada/C++/Python-influenced OOP scripting language (class/is/begin/end, routine/construct, this->, str_split/str_join, arrays, if/while, print) / CPython WASI',
        'https://github.com/malcolmraine/RonaScript',
        [
            (_RONA_CTRL_1, 'Appleseed, John K age=34\n'),
            (_RONA_CTRL_2, 'fib_sum=33 fib7=13\n'),
            (_RONA_CTRL_3, '2:4:10:8->29\n'),
            (_RONA_CTRL_4, 'alpha\t"1"|beta\n'),
        ],
        [
            'var x: int = "not an int";\n',
            'print(undefined_ident);\n',
            'class Broken is begin\nvar x: int = 1;\n',
            'var z: int = 10 / 0;\n',
        ],
    ),
    'basiliskbeta86053': (
        'Basilisk-Beta',
        'Basilisk-Beta CJam-inspired stack esolang ("..." strings, \'X chars, c</c>, o/implicit stdout, arithmetic, :X/gX/s jumps, [Y]X/fX/?XY functions) / CPython WASI',
        'https://github.com/IfElifElse/Basilisk-Beta',
        [
            (_BASIL_CTRL_1, '9 Hello, World!\n'),
            (_BASIL_CTRL_2, '14:1011yesskipokokok\n'),
            (_BASIL_CTRL_3, '54321-35heXYllohZllor2\n'),
            (_BASIL_CTRL_4, '313293abc402KEEP\nEND'),
        ],
        [
            '"unterminated string',
            '[45+',
            '+',
            '1gZ',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86053a.py', k], tests, ref)
