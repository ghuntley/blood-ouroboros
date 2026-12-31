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


def emit_pragmata(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pragmata wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'Pragmata.main() {\n'
        '    vprintln("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'pragmata84004')


def _cove_str_expr(s):
    if not s:
        return '""'
    parts = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == '"':
            j = i + 1
            while j < n and s[j] != "'":
                j += 1
            parts.append("'" + s[i:j] + "'")
            i = j
        else:
            j = i + 1
            while j < n and s[j] != '"':
                j += 1
            parts.append('"' + s[i:j] + '"')
            i = j
    return ' .. '.join(parts)


def emit_cove(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cove wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    segs = []
    if left:
        segs.append(_cove_str_expr(left))
    segs.append('"' + D + '"')
    if right:
        segs.append(_cove_str_expr(right))
    prog = 'print(' + ' .. '.join(segs) + ');\n'
    return _make_source(raw, prog, 'cove84004')


def emit_gstack(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" @io.puts\n'
    return _make_source(raw, prog, 'gstack84004')


wrap = {
    'pragmata84004': emit_pragmata,
    'cove84004': emit_cove,
    'gstack84004': emit_gstack,
}


_PRAGMATA_CTRL_1 = """\
// Pragmata v0.1 syntax: func, Pragmata.main, let/var, if/else, vprintln
func add(a: Int, b: Int) -> Int {
    return a + b
}

func fib(n: Int) -> Int {
    if n < 2 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

Pragmata.main() {
    let x: Int = 10
    var y: Int = 20
    y = y + x
    if y > 20 {
        vprintln("greater")
    } else {
        vprintln("not greater")
    }
    vprintln(add(x, y))
    vprintln(fib(8))
}
"""

_PRAGMATA_CTRL_2 = """\
// Pragmata v0.2/v0.3 imports, Type: var syntax, while, boolean ops
import python
import cpp

Int: target = 6
Int: guess = 1
Int: fact = 1

while guess <= target {
    fact = fact * guess
    guess = guess + 1
}

Bool: ok = (fact == 720) && !(false || (3 > 5))
String: label = "fact="
vprintln(label)
vprintln(fact)
vprintln(ok)
"""

_PRAGMATA_CTRL_3 = """\
func classify(n: Int) -> String {
    if n < 0 {
        return "neg"
    } else if n == 0 {
        return "zero"
    } else {
        return "pos"
    }
}

Pragmata.main() {
    let a: Int = -17
    let b: Int = 5
    vprintln(a / b)
    vprintln(a % b)
    vprintln(classify(-4))
    vprintln(classify(0))
    vprintln(classify(9))
    vprintln("hi-" + "prag")
}
"""

_PRAGMATA_CTRL_4 = """\
func sum_range(lo: Int, hi: Int) -> Int {
    var acc: Int = 0
    var i: Int = lo
    while i <= hi {
        if i % 2 == 0 || i == 5 {
            acc = acc + i
        }
        i = i + 1
    }
    return acc
}

Pragmata.main() {
    let res: Int = sum_range(1, 6)
    vprintln(res)
    vprintln(res != 17)
}
"""


_COVE_CTRL_1 = """\
class Person {
    str name;
    num health;

    Person(n, h)
        this::name = n;
        this::health = h;
    end

    getName()
        return this::name;
    end
}

new Person("Bryan", 100) p;
print(p::getName());
p::health = 90;
print(p::name .. ":" .. p::health);
"""

_COVE_CTRL_2 = """\
print(add(1, 2));

function greet(who)
    print("hi " .. who);
end

function add(a, b)
    return a + b;
end

tbl profile = {
    name = "Ada";
    role = "eng";
}

print(profile.name);
profile.role = "arch";
print(profile.role);

tbl obj = { fn = greet; }
obj.fn("Ada");
"""

_COVE_CTRL_3 = """\
num acc = 0;
for i = 0, i < 5, i++ do
    acc = acc + i;
end
print(acc);

num count = 3;
while count > 0 do
    print(count);
    count--;
end

if (10 > 5 and 2 ~= 3) | 0 then
    print("ok-" .. ++count);
end
"""

_COVE_CTRL_4 = """\
function fact(n)
    if n < 2 then
        return 1;
    end
    return n * fact(n - 1);
end

function noop()
    num z = 42;
end

num half = 2.5;
print(half * 3);
print(fact(6));
print(noop());
print(17 % 5);
"""


_GSTACK_CTRL_1 = """\
@list.new create objects

define object.new
{
    @hash.new create obj
    obj "name" "object" @hash.put
    obj "printname" "object.printname" @hash.put
    objects obj @list.append
    obj
}

define object.printname
{
    create self
    self "name" @hash.get
    @io.puts
    @newline
}

define player.new
{
    @object.new create player
    player "name" "player" @hash.set
    player
}

define printnames
{
    objects @list.length create len
    0 create i
    0 create obj
    while { i len @lt }
    {
        objects i @list.get set obj
        obj
        obj "printname" @hash.get @call
        i 1 @add set i
    }
}

@object.new
@player.new
@printnames
"""

_GSTACK_CTRL_2 = """\
10 create value
{
    20 create value
    value @debug.println
}
value @debug.println

{
    35 set value
    value @debug.println
}
value @debug.println

20 6 @sub 3 @mul 5 @add 7 @div 4 @mod @debug.println
"""

_GSTACK_CTRL_3 = """\
@strbuf.new create mybuffer
mybuffer 'c' @strbuf.char
mybuffer "at:" @strbuf.str
mybuffer 42 @tostring @strbuf.str
mybuffer @strbuf.tostring @io.puts
@newline
mybuffer @strbuf.clear
mybuffer "fresh" @strbuf.str
mybuffer @strbuf.tostring @io.puts
@newline
"""

_GSTACK_CTRL_4 = """\
@list.new create mylist
mylist 10 @list.append
mylist 30 @list.append
mylist 20 0 @list.set
mylist 0 @list.get @debug.println
mylist @list.length @debug.println
mylist @list.depend
mylist @list.length @debug.println

@hash.new create mytable
mytable "k" 99 @hash.put
mytable "k" @hash.exists @debug.println
mytable "k" @hash.remove
mytable "k" @hash.exists @debug.println

10 create val1
{
    55 create val2
    @closure.new create myclosure
    myclosure @closure.capture
    myclosure
}
create cl
cl "val2" @closure.get @debug.println
cl "val2" 77 @closure.set
cl "val2" @closure.get @debug.println
"""


SPECS = {
    'pragmata84004': (
        'Pragmata-programming-language',
        'Pragmata statically-typed imperative language (func, Pragmata.main, let/var/Type: decls, Int/Bool/String, if/else, while, return, vprintln, // comments) / CPython WASI',
        'https://github.com/moamen19780-jpg/Pragmata-programming-language',
        [
            (_PRAGMATA_CTRL_1, 'greater\n40\n21\n'),
            (_PRAGMATA_CTRL_2, 'fact=\n720\ntrue\n'),
            (_PRAGMATA_CTRL_3, '-3\n-2\nneg\nzero\npos\nhi-prag\n'),
            (_PRAGMATA_CTRL_4, '17\nfalse\n'),
        ],
        [
            'Pragmata.main() {\n    let x: Int = 5\n    x = 6\n}\n',
            'let x: Int = "bad"\n',
            'vprintln(missing_var)\n',
        ],
    ),
    'cove84004': (
        'cove',
        'Cove lightweight stack-based language with Lua-like syntax (num/str, ++/--, .., if/then/end, while/do/end, for, function/return, tbl, class/new/this::/inst::, print) / CPython WASI',
        'https://github.com/zoolah/cove',
        [
            (_COVE_CTRL_1, 'Bryan\nBryan:90\n'),
            (_COVE_CTRL_2, '3\nAda\narch\nhi Ada\n'),
            (_COVE_CTRL_3, '10\n3\n2\n1\nok-1\n'),
            (_COVE_CTRL_4, '7.5\n720\n0\n2\n'),
        ],
        [
            'tbl t = { a = 1; };\nprint(t.missing);\n',
            'num x = 10 / 0;\nprint(x);\n',
            'if 1 then\nprint("unterminated");\n',
        ],
    ),
    'gstack84004': (
        'Gstack',
        'Gstack dynamic lexically-scoped stack language ({ ... } scopes, create/set, define/@call, while, @io.puts/@debug.println, @add/@sub/@mul/@div/@mod/@lt, @list/@hash/@strbuf/@closure) / CPython WASI',
        'https://github.com/goodpaul6/Gstack',
        [
            (_GSTACK_CTRL_1, 'object\nplayer\n'),
            (_GSTACK_CTRL_2, '20\n10\n35\n35\n2\n'),
            (_GSTACK_CTRL_3, 'cat:42\nfresh\n'),
            (_GSTACK_CTRL_4, '20\n2\n1\n1\n0\n55\n77\n'),
        ],
        [
            '@io.puts\n',
            '10 set missing_var\n',
            '@nonexistent.fn\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84004a.py', k], tests, ref)
