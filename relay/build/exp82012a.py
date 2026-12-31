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


def emit_cskript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CSkript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('%', '\\%').replace('{', '\\{')
    er = _escape_c_double(right).replace('%', '\\%').replace('{', '\\{')
    prog = 'on load:\n    print "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'cskript82012')


def emit_gublan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Gublan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'gublan82012')


def emit_brackies(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'brackies82012')


def emit_brown(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Brown wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'brown82012')


def emit_protag(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ProTag wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import:\n'
        '  !protag/debug.pt\n'
        'in:\n'
        '  print["' + _escape_c_double(left) + D + _escape_c_double(right) + '"]\n'
    )
    return _make_source(raw, prog, 'protag82012')


def emit_noct(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Noct wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = (
        'room start "Start":\n'
        '    on enter:\n'
        '        end "' + el + D + er + '"\n'
    )
    return _make_source(raw, prog, 'noct82012')


def _encode_kitty_str(s):
    out = []
    run = []
    for ch in s:
        o = ord(ch)
        if o == 0:
            raise ValueError('NUL byte not supported by kitty 0rP wrapper')
        if 32 <= o <= 126 and ch != '"':
            run.append(ch)
        else:
            if run:
                out.append('"' + ''.join(run) + '"')
                run = []
            if o < 16:
                out.append(f'{o:X}')
            else:
                q, r = divmod(o, 15)
                if r == 0:
                    out.append(f'{q:X}F*')
                else:
                    out.append(f'{q:X}F*{r:X}+')
    if run:
        out.append('"' + ''.join(run) + '"')
    return ''.join(out)


def emit_kitty(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = _encode_kitty_str(left) + '"' + D + '"' + _encode_kitty_str(right) + '0rP;\n'
    return _make_source(raw, prog, 'kitty82012')


wrap = {
    'cskript82012': emit_cskript,
    'gublan82012': emit_gublan,
    'brackies82012': emit_brackies,
    'brown82012': emit_brown,
    'protag82012': emit_protag,
    'noct82012': emit_noct,
    'kitty82012': emit_kitty,
}


# --- Positive controls & negative checks ---

_CSKRIPT_CTRL_1 = """\
options:
    tag: "[CS2]"
    bonus_hp: 50

function "bonus":
    set {_base} to arg 1
    set {_amt} to arg 2
    return {_base} + {_amt}

on load:
    set {_hp} to call "bonus" with 100, {@bonus_hp}
    print "{@tag} hp=%{_hp}%"
"""

_CSKRIPT_CTRL_2 = """\
on load:
    split "ak47,m4a1,awp" by "," into {_guns::*}
    remove "m4a1" from {_guns::*}
    add "deagle" to {_guns::*}
    sort {_guns::*}
    reverse {_guns::*}
    set {_first} to first element of {_guns::*}
    set {_cnt} to size of {_guns::*}
    set {_all} to join {_guns::*} with ", "
    print "n=%{_cnt}% first=%{_first}% all=%{_all}%"
    loop 3 times:
        print "t=%loop-number%"
"""

_CSKRIPT_CTRL_3 = """\
on load:
    set {_i} to 0
    set {_sum} to 0
    while {_i} < 8:
        add 1 to {_i}
        if {_i} = 3 then continue
        if {_i} = 6 then break
        add {_i} to {_sum}
    set {_tag} to "ok" if {_sum} > 10 else "low"
    set {_txt} to replace "O" with "0" in uppercase {_tag}
    print "%{_sum}%:%{_txt}%:%clamp(15, 0, 10)%"
"""

_GUBLAN_CTRL_1 = """\
const prefix = "score"
name = "sam"
a = 12
b = 30
swap a b
print prefix, name, string(a), number("7") + b
"""

_GUBLAN_CTRL_2 = """\
nums = [1, 2, 3, 4, 5, 6]
evens = filter(nums, x => x % 2 == 0)
sq = map(evens, x => x * x)
total = reduce(sq, (a, b) => a + b, 0)
print total, tojson(take(sq, 2)), gcd(48, 18), hypot(3, 4)
"""

_GUBLAN_CTRL_3 = """\
function classify(n)
    local res = "other"
    match n
        case 1
            res = "one"
        case 2
            res = "two"
    end
    return res
end

i = 0
until i == 3
    i = i + 1
end

try
    assert i == 3
    throw "boom"
catch err
    print classify(2), err, i
end
"""

_BRACKIES_CTRL_1 = """\
var x:Int = 200, y:Flt = 2.5;
var ok:Bool = "hello".equals("world");
println(x.toString().concat(":").concat(x.typeString()));
println("Hello".length());
println("Hello ".concat("World!"));
println("Hello".concat(123));
println(ok);
"""

_BRACKIES_CTRL_2 = """\
var lst:List[Int] = [1, 2, 3];
println(lst.typeString());
println(lst.pop());
println(lst.push(99));
println(lst.length());
"""

_BRACKIES_CTRL_3 = """\
function fact:Int(_n:Int) {
    if (_n <= 1) return 1;
    return _n * fact(_n - 1);
}

var i:Int = 1;
var acc:Int = 0;
while (i <= 5) {
    acc = acc + fact(i);
    i = i + 1;
}
write("sum=");
println(acc);
"""

_BROWN_CTRL_1 = """\
mut u = 0;
while (u < 3) {
    if (u == 1)
        out "mid";
    else
        out u;
    u = u + 1;
}
out 4 and 2;
out 0 and 0;
out "this" + "okay";
"""

_BROWN_CTRL_2 = """\
proc bump(mut b, delta) {
    b = b + delta;
    out b;
}

let base = 10;
mut cur = base + 5;
bump(cur, 7);
out cur;
"""

_BROWN_CTRL_3 = """\
let limit = 5;
mut a = 1;
mut prod = 1;
while (a <= limit) {
    prod = prod * a;
    a = a + 1;
}
if (prod > 100)
    out prod;
else
    out 0;
"""

_PROTAG_CTRL_1 = """\
import:
  !protag/debug.pt
in:
  print"Hello ""World"
  print["A", "-", "B"]
  (print: "ok")
"""

_PROTAG_CTRL_2 = """\
import:
  !protag/rules.pt
to-unique:
  { a = 1, b = 2, a = 3, c = 4, c = 5 }
"""

_PROTAG_CTRL_3 = """\
import:
  !protag/debug.pt
in:
  6 <: ^natural
  "aaabc" <: `a+bc`
  ^natural (= ^integer
  print(1 & 3/4)
"""

_NOCT_CTRL_1 = """\
item key "Rusty Key"
var health = 100
flag power = false

room cell "Cell":
    door exit -> hall locked requires key
    object switch "Light Switch"

    on enter:
        say "HP: {health}"
        if not has(key):
            give key
            say "Got key"
        set power, true
        if power and has(key):
            end "Ready"

room hall "Hallway":
    on enter:
        end "Done"
"""

_NOCT_CTRL_2 = """\
var a = 7
var b = 5
flag ok = false

room start "Start":
    on enter:
        set a, (a * b) + 3
        if a >= 38 and not ok:
            set ok, true
        if ok:
            end "val={a} ok={ok}"
"""

_NOCT_CTRL_3 = """\
item badge "ID Badge"

room lobby "Lobby":
    door north -> vault locked requires badge
    object desk "Desk"
    on enter:
        give badge
        unlock north
        take badge
        if has(badge):
            end "still"
        else:
            end "unlocked"

room vault "Vault":
    on enter:
        end "inside"
"""

_KITTY_CTRL_1 = """\
"Hello World"A0rP;
"""

_KITTY_CTRL_2 = """\
34+n A o 55*n A o 34<n 43<n A o ;
"""

_KITTY_CTRL_3 = """\
501.
:nAo1-:?!;01.
"""


SPECS = {
    'cskript82012': (
        'CSkript',
        'CSkript CounterStrikeSharp scripting language (options/on load/function/vars/lists/loops/interpolation/print) / CPython WASI',
        'https://github.com/MarzzzDev/CSkript',
        [
            (_CSKRIPT_CTRL_1, '[CS2] hp=150\n'),
            (_CSKRIPT_CTRL_2, 'n=3 first=deagle all=deagle, awp, ak47\nt=1\nt=2\nt=3\n'),
            (_CSKRIPT_CTRL_3, '12:0K:10\n'),
        ],
        [
            'on load:\n    print "unterminated\n',
            'on load:\n    set {_x} to call "missing_fn" with 1\n',
        ],
    ),
    'gublan82012': (
        'gublan',
        'Gublan English-like programming language (const/local/lambdas/map/filter/reduce/match/try-catch/assert/print) / CPython WASI',
        'https://github.com/gublans/gublan',
        [
            (_GUBLAN_CTRL_1, 'score sam 30 19\n'),
            (_GUBLAN_CTRL_2, '56 [4,16] 6 5\n'),
            (_GUBLAN_CTRL_3, 'two boom 3\n'),
        ],
        [
            'const x = 1\nx = 2\nprint x\n',
            'assert 1 == 2\n',
        ],
    ),
    'brackies82012': (
        'brackies-working',
        'Brackies statically-typed imperative language (Int/Flt/Str/Bool/List[T]/function/while/methods/write/println) / CPython WASI',
        'https://github.com/andydevs69420/brackies-working',
        [
            (_BRACKIES_CTRL_1, '200:Int\n5\nHello World!\nnull\nfalse\n'),
            (_BRACKIES_CTRL_2, 'List_of_Int\n3\n3\n3\n'),
            (_BRACKIES_CTRL_3, 'sum=153\n'),
        ],
        [
            'var x:Int = "wrong_type";\nprintln(x);\n',
            'var x:Int = 1\n',
        ],
    ),
    'brown82012': (
        'Brown',
        'Brown C-like imperative language (let/mut/proc/while/if-else/and/out) / CPython WASI',
        'https://github.com/Belovedbb/Brown',
        [
            (_BROWN_CTRL_1, '0\nmid\n2\n1\n0\nthisokay\n'),
            (_BROWN_CTRL_2, '22\n15\n'),
            (_BROWN_CTRL_3, '120\n'),
        ],
        [
            'let x = 5;\nx = 6;\nout x;\n',
            'mut x = 5\nout x;\n',
        ],
    ),
    'protag82012': (
        'protag',
        'ProTag homoiconic Property Record Object & tree-automata language (import/in/maps/to-unique/sets/print) / CPython WASI',
        'https://github.com/kieda/protag',
        [
            (_PROTAG_CTRL_1, 'Hello World\nA-B\nok\n'),
            (_PROTAG_CTRL_2, '{b = 2, a = 3, c = 5}\n'),
            (_PROTAG_CTRL_3, 'true\ntrue\ntrue\n7/4\n'),
        ],
        [
            'in:\n  print("no debug import")\n',
            'in:\n  { a = 1\n',
        ],
    ),
    'noct82012': (
        'noct-dsl-compiler',
        'Noct survival-horror text-adventure DSL (item/var/flag/room/door/object/on enter/static type checker) / CPython WASI',
        'https://github.com/m1tqq/noct-dsl-compiler',
        [
            (_NOCT_CTRL_1, 'HP: 100\nGot key\nReady\n'),
            (_NOCT_CTRL_2, 'val=38 ok=true\n'),
            (_NOCT_CTRL_3, 'unlocked\n'),
        ],
        [
            'room cell "Cell":\n    door exit -> hal\n',
            'var x = true\nroom r "R":\n    on enter:\n        end "ok"\n',
        ],
    ),
    'kitty82012': (
        'kitty',
        'kitty (^w^) 2D Fish-inspired hex stack esolang (The Litterbox grid, 0-9A-F, ./?/!/g/p/0rP;) / CPython WASI',
        'https://github.com/vimkat/kitty',
        [
            (_KITTY_CTRL_1, 'Hello World\n'),
            (_KITTY_CTRL_2, '7\n25\n10\n'),
            (_KITTY_CTRL_3, '5\n4\n3\n2\n1\n'),
        ],
        [
            '01-01-.',
            '"unterminated;',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82012a.py', k], tests, ref)
