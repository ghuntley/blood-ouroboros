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


def emit_zern(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zern wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'include "io.zr"\n\n'
        'func main[] : i64\n'
        '    io.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
    )
    return _make_source(raw, prog, 'zern82052')


def emit_raz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'module Main;\n'
        'import Out;\n\n'
        'proc main*;\n'
        'begin\n'
        '    Out.str("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        'end;\n\n'
        'end Main.\n'
    )
    return _make_source(raw, prog, 'raz82052')


def emit_yate(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lp = left.split('-')
    rp = right.split('-')
    parts = []
    for seg in lp[:-1]:
        if seg:
            parts.append('wO"' + seg + '-')
        parts.append('uOBS-')
    parts.append('wO"' + lp[-1] + D + rp[0] + '-')
    for seg in rp[1:]:
        parts.append('uOBS-')
        if seg:
            parts.append('wO"' + seg + '-')
    parts.append('.')
    return _make_source(raw, ''.join(parts), 'yate82052')


def emit_freezy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('FreezyLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'freezy82052')


def _formin_tokens(s, needed_chars):
    toks = []
    buf = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        o = ord(c)
        need_char = (c in ("'", '|', '\n', '\r', '\t') or o < 32 or o == 127)
        if not need_char and c == '/' and i + 1 < n and s[i + 1] == '#':
            # Split between '/' and '#' so '/#' never appears unescaped inside token stream
            buf.append('/')
            toks.append(('lit', ''.join(buf)))
            buf = []
            i += 1
            continue
        if need_char:
            if buf:
                toks.append(('lit', ''.join(buf)))
                buf = []
            needed_chars.add(o)
            toks.append(('var', f'c{o}'))
        else:
            buf.append(c)
        i += 1
    if buf:
        toks.append(('lit', ''.join(buf)))
    return toks


def emit_formin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    needed = set()
    ltoks = _formin_tokens(left, needed)
    rtoks = _formin_tokens(right, needed)
    if ltoks and ltoks[-1][0] == 'lit' and rtoks and rtoks[0][0] == 'lit':
        mid = [('lit', ltoks[-1][1] + D + rtoks[0][1])]
        merged = ltoks[:-1] + mid + rtoks[1:]
    elif ltoks and ltoks[-1][0] == 'lit':
        merged = ltoks[:-1] + [('lit', ltoks[-1][1] + D)] + rtoks
    elif rtoks and rtoks[0][0] == 'lit':
        merged = ltoks + [('lit', D + rtoks[0][1])] + rtoks[1:]
    else:
        merged = ltoks + [('lit', D)] + rtoks

    lines = [f'achar#/c{o}|{o}/#' for o in sorted(needed)]
    tok_strs = [f"'{val}'" if kind == 'lit' else val for kind, val in merged]
    lines.append('spewmult#/' + '|'.join(tok_strs) + '/#')
    lines.append('bye\n')
    return _make_source(raw, '\n'.join(lines), 'formin82052')


def emit_zymux(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zymux wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'entry {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zymux82052')


def emit_brewcode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BrewCodeLanguage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        "Let's brew a coffee\n"
        '  serve "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'Your coffee is ready\n'
    )
    return _make_source(raw, prog, 'brewcode82052')


wrap = {
    'zern82052': emit_zern,
    'raz82052': emit_raz,
    'yate82052': emit_yate,
    'freezy82052': emit_freezy,
    'formin82052': emit_formin,
    'zymux82052': emit_zymux,
    'brewcode82052': emit_brewcode,
}


# --- Positive controls & negative checks ---

_ZERN_CTRL_1 = """\
include "io.zr"

func step[x: i64] : i64
    return x * 2 + 1

func main[] : i64
    i := 0
    total := 0
    while i < 5
        i = i + 1
        if i == 3
            continue
        total = total + i->step()
    io.println(total)
    return 0
"""

_ZERN_CTRL_2 = """\
include "io.zr"

func main[] : i64
    v, err := "42"->parse_i64()
    if err
        io.println("err")
    else if v == 42
        io.println((-7)->abs() + v)
    else
        io.println("other")
    return 0
"""

_ZERN_CTRL_3 = """\
include "io.zr"

func main[] : i64
    n := 0
    while true
        n = n + 1
        if n > 4
            break
    io.println(n)
    return 0
"""

_RAZ_CTRL_1 = """\
module Gcd;
import Out;

proc gcd(a, b: I64): I64;
var t: I64;
begin
    while b # 0 do
        t := a mod b;
        a := b;
        b := t;
    end;
    return a;
end;

proc main*;
begin
    Out.int(gcd(1071, 462));
    Out.ln();
end;

end Gcd.
"""

_RAZ_CTRL_2 = """\
module Loops;
import Out;

var sum, i: I64;

proc main*;
begin
    sum := 0;
    for i := 1 to 6 do
        if i mod 2 = 0 then
            sum := sum + i;
        end;
    end;
    Out.str("sum=");
    Out.int(sum);
    Out.ln();
end;

end Loops.
"""

_RAZ_CTRL_3 = """\
module DeferMatch;
import Out;

proc run(k: I64);
begin
    defer Out.str("!");
    match k of
        1: Out.str("one");
      | 2: Out.str("two");
    else
        Out.str("other");
    end;
end;

proc main*;
begin
    run(2);
    Out.ln();
end;

end DeferMatch.
"""

_YATE_CTRL_1 = """\
vB-a
vE-b
mVb-a
zOVa-
uOLB-.
"""

_YATE_CTRL_2 = """\
vN-x
gVx-U-(wO"gt3-)(wO"le3-)
eVx-N-(wO"=4-)(wO"!=4-)
uOLB-.
"""

_YATE_CTRL_3 = """\
fp(wO"fn:-zOVa-)
vSB-a
qpuOLB-.
"""

_FREEZY_CTRL_1 = """\
fun plus(a, b,) {
    a + b
}

# anonymous function call
let a = fn (a, b) { a + b }(1, 4)
print a

if plus(2, 5) > 7
    then print "wut"
    else print "jay"
"""

_FREEZY_CTRL_2 = """\
fun fact(n) {
    if n <= 1
        then 1
        else n * fact(n - 1)
}

let name = "peter"
let age = fact(4)
print name ~ age
"""

_FREEZY_CTRL_3 = """\
fun make_adder(k) {
    fn (x) { x + k }
}

let add9 = make_adder(9)
print add9(11)
"""

_FORMIN_CTRL_1 = """\
create#/x|1|int/#
mark#/loop/#
add#/x|x|2/#?
add#/x|x|10/#
ifgo#/x|<|20|loop|_/#
spew#/x/#
bye
"""

_FORMIN_CTRL_2 = """\
spewmult#/'1'|','/#
go#/p2/#
go#/p3/#
bye

mark#/p2/#
spewmult#/'2'|','/#
goback#//#

mark#/p3/#
spewmult#/'3'/#
goback#//#
"""

_FORMIN_CTRL_3 = """\
create#/word|'drawer'/#
str#/rev|word|word/#
str#/up|word|word/#
list#/create|items/#
list#/push|items|word/#
list#/push|items|'END'/#
list#/get|first|items|1/#
list#/len|cnt|items/#
spew#/first|cnt/#
bye
"""

_ZYMUX_CTRL_1 = """\
entry {
    let swap = func(a, b) { return [b, a]; };
    let [x, y] = [2, 1];
    [x, y] = swap(x, y);
    print($"x={x},y={y}");
}
"""

_ZYMUX_CTRL_2 = """\
func sum_even(n) {
    let total = 0;
    for (let i = 1; i <= n; i += 1) {
        if (i % 2 == 0) {
            total += i;
        }
    }
    return total;
}

entry {
    try {
        let s = sum_even(8);
        if (s > 10) {
            raise s;
        }
    } catch (e) {
        print(e);
    }
}
"""

_ZYMUX_CTRL_3 = """\
enum Color { RED = 1, GREEN = 2 }

entry {
    let c = Color.GREEN;
    match (c) {
        case 1 => { print("red"); }
        case 2 => { print("green"); }
        default => { print("none"); }
    }
}
"""

_BREW_CTRL_1 = """\
Let's brew a coffee
  cup blackCoffee;
  cup water;
  blackCoffee = 10;
  water = 4;
  percolate(blackCoffee stronger 0) {
    sip(blackCoffee weaker 5) {
      serve "low";
    } gulp {
      serve "high";
    }
    blackCoffee = blackCoffee - water;
  }
Your coffee is ready
"""

_BREW_CTRL_2 = """\
Let's brew a coffee
  brew cup double(cup x;) {
    pour x * 2;
  }
  cup r;
  r = double(7) + 3;
  serve r;
Your coffee is ready
"""

_BREW_CTRL_3 = """\
Let's brew a coffee
  lungo msg;
  msg = "ok";
  sip ((1 same 1) also (3 stronger 2)) {
    serve msg;
  } gulp {
    serve "bad";
  }
Your coffee is ready
"""


SPECS = {
    'zern82052': (
        'zern',
        'Zern indentation-based systems language (include/func[]/:=/while/if/UFCS ->/io.println) / CPython WASI',
        'https://github.com/antpiasecki/zern',
        [
            (_ZERN_CTRL_1, '28\n'),
            (_ZERN_CTRL_2, '49\n'),
            (_ZERN_CTRL_3, '5\n'),
        ],
        [
            'include "io.zr"\nfunc helper[] : i64\n    return 1\n',
            'include "io.zr"\nfunc main[] : i64\n    x = 5\n    io.println(x)\n',
        ],
    ),
    'raz82052': (
        'raz',
        'raz Wirth-tradition systems language (module/import Out/proc/begin-end/var/for/match/defer/Out.str) / CPython WASI',
        'https://github.com/ldiaz94/raz',
        [
            (_RAZ_CTRL_1, '21\n'),
            (_RAZ_CTRL_2, 'sum=12\n'),
            (_RAZ_CTRL_3, 'two!\n'),
        ],
        [
            'module A; import Out; proc main*; begin Out.str("hi"); end; end B.\n',
            'module A; import Out; proc main*; begin y := 1; end; end A.\n',
        ],
    ),
    'yate82052': (
        'YATE',
        'YATE reverse-octal text esolang (R-Z/N-U/V-vars/- strings/a-d arith/e-g-l conds/f-q procs/w-z-u I/O) / CPython WASI',
        'https://github.com/kevidryon2/YATE',
        [
            (_YATE_CTRL_1, '30\n'),
            (_YATE_CTRL_2, 'gt3=4\n'),
            (_YATE_CTRL_3, 'fn:9\n'),
        ],
        [
            'wO"unclosed.',
            'qX.',
        ],
    ),
    'freezy82052': (
        'FreezyLang',
        'FreezyLang functional/imperative language (fun/fn lambdas/let/if-then-else/~ concat/print) / CPython WASI',
        'https://github.com/ccntrq/FreezyLang',
        [
            (_FREEZY_CTRL_1, '5\njay\n'),
            (_FREEZY_CTRL_2, 'peter24\n'),
            (_FREEZY_CTRL_3, '20\n'),
        ],
        [
            'print unknown_var\n',
            'let x = "unterminated\nprint x\n',
        ],
    ),
    'formin82052': (
        'Formin',
        'Formin symbolic flow-based language (command#/.../# create/achar/spew/spewmult/ifgo/mark/go/goback/str/list/?/!) / CPython WASI',
        'https://github.com/CapinolDev/Formin',
        [
            (_FORMIN_CTRL_1, '23\n'),
            (_FORMIN_CTRL_2, '1,2,3'),
            (_FORMIN_CTRL_3, 'REWARD 2\n'),
        ],
        [
            'go#/missing_mark/#\nbye\n',
            'create#/x|1/#\ncreate#/x|2/#!\nbye\n',
        ],
    ),
    'zymux82052': (
        'zymux',
        'Zymux multi-paradigm language (entry/let/destructuring/func closures/for/match/enum/try-catch-raise/$"..."/print) / CPython WASI',
        'https://github.com/Larmix0/zymux',
        [
            (_ZYMUX_CTRL_1, 'x=1,y=2\n'),
            (_ZYMUX_CTRL_2, '20\n'),
            (_ZYMUX_CTRL_3, 'green\n'),
        ],
        [
            'let x = 10;\n',
            'entry {\n    print(missing);\n}\n',
        ],
    ),
    'brewcode82052': (
        'BrewCodeLanguage',
        'BrewCodeLanguage coffee EBNF language (Let\'s brew a coffee/brew/pour/cup/lungo/percolate/sip/gulp/serve) / CPython WASI',
        'https://github.com/Vigrel/BrewCodeLanguage',
        [
            (_BREW_CTRL_1, 'high\nhigh\nlow\n'),
            (_BREW_CTRL_2, '17\n'),
            (_BREW_CTRL_3, 'ok\n'),
        ],
        [
            'serve "missing framing";\n',
            "Let's brew a coffee\n  x = 1;\nYour coffee is ready\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82052a.py', k], tests, ref)
