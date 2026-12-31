"""Wave 840 Lane 43 (`exp84043a`): Emailang, Xiric, stitch, flannel."""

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


def emit_emailang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    prog = f'("print", "{_escape_c_double(pre)}{D}{_escape_c_double(post)}") > <io@std.com>;\n'
    return _make_source(raw, prog, 'emailang84043')


def emit_xiric(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xiric wrapper requires trailing LF')
    pre, post = raw[:-1].split(D)
    prog = f'print("{_escape_c_double(pre)}{D}{_escape_c_double(post)}")\n'
    return _make_source(raw, prog, 'xiric84043')


def _encode_stitch_body(s):
    if not s:
        return '""'
    if not s.startswith('\n') and not s.startswith("'") and not s.endswith("'") and "'''" not in s:
        return "'''" + s + "'''"
    out = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == '\n':
            out.append('$lf')
            i += 1
        elif s[i] == "'":
            out.append("@'")
            i += 1
        else:
            j = s.find("'''", i)
            if j < 0:
                j = n
            while j > i and s[j - 1] == "'":
                j -= 1
            if j == i:
                out.append("@'")
                i += 1
            else:
                out.append("'''" + s[i:j] + "'''")
                i = j
    return ''.join(out)


def emit_stitch(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('stitch wrapper requires trailing LF')
    body = raw[:-1]
    prog = f'@echo {_encode_stitch_body(body)}\n'
    return _make_source(raw, prog, 'stitch84043')


def emit_flannel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    prog = (
        'function main() {\n'
        f'    print("{_escape_c_double(pre)}{D}{_escape_c_double(post)}");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'flannel84043')


wrap = {
    'emailang84043': emit_emailang,
    'xiric84043': emit_xiric,
    'stitch84043': emit_stitch,
    'flannel84043': emit_flannel,
}


_EMAILANG_CTRL_1 = """\
!servername.com;
!<username@servername.com>{
    "^foo$" {
        ("println", "Received mail:", @content) > <io@std.com>;
    };
    "^bar$" {
        ("println", "Received classified information!") > <io@std.com>;
    };
};
("foo", "Have a great day!") > <username@servername.com>;
("bar", "Important document", "Nuclear launch code: 12345") > <username@servername.com>;
("foo", "How was your weekend?") > <username@servername.com>;
"""

_EMAILANG_CTRL_2 = """\
!alpha.net;
!beta.org;
!<alice@alpha.net>{
    "^start$" {
        ("ping", @content) > <bob@beta.org>;
    };
    "^reply:" {
        ("println", @self, "got", @subject, "from", @sender, "->", @content) > <io@std.com>;
    };
};
!<bob@beta.org>{
    "^ping$" {
        ("reply:pong", @content) > @sender;
    };
};
("start", "42") > <alice@alpha.net>;
"""

_EMAILANG_CTRL_3 = """\
# Regex routing and print vs println
!alerts.org;
!<triage@alerts.org>{
    "^(warn|err):[0-9]+$" {
        ("print", "[", @subject, "] ") > <io@std.com>;
        ("println", @content) > <io@std.com>;
    };
};
("info:0", "ignored") > <triage@alerts.org>;
("warn:7", "disk", "low") > <triage@alerts.org>;
("err:99", "halt") > <triage@alerts.org>;
"""

_EMAILANG_CTRL_4 = """\
!relay.io;
!<sink@relay.io>;
!<hub@relay.io>{
    ".*" {
        ("println", "log", @subject) > <io@std.com>;
    };
    "^vip$" {
        ("println", "VIP:", @content, @attachments) > <io@std.com>;
    };
};
("noop", "ok") > <sink@relay.io>;
("vip", "gold", "a", "b") > <hub@relay.io>;
("println",) > <io@std.com>;
"""


_XIRIC_CTRL_1 = """\
define fibonacci(n) -> do
    if n <= 1 do
        return n
    end
    return fibonacci(n - 1) + fibonacci(n - 2)
end

for i = 0 to 7 do
    print(fibonacci(i))
end
"""

_XIRIC_CTRL_2 = """\
define make_adder(k) -> define(x) -> x + k
set add5 = make_adder(5)
set v = add5(10)
v += 3
v *= 2
print(v)
print(17 // 5)
print(17 % 5)
print(2 ^ 6)
if v > 40 do
    print("gt40")
elif v == 36 do
    print("eq36")
else do
    print("other")
end
"""

_XIRIC_CTRL_3 = """\
set text = "Hello World"
set words = split(upper(text), " ")
print(words)
print(join(words, "-"))
print(replace(text, "World", "Xiric"))
set nums = range(1, 5)
append(nums, 9)
set popped = pop(nums, 1)
print(popped)
print(len(nums))
print(nums[0] + nums[-1])
"""

_XIRIC_CTRL_4 = """\
set acc = 0
set i = 0
while i < 10 do
    i += 1
    if i % 2 == 0 do
        continue
    end
    if i > 7 do
        break
    end
    acc += i
end
print(acc)
print(not false and (3 < 4 or false))
print(abs(-42) + floor(3.9))
"""


_STITCH_CTRL_1 = """\
# Basic stitch vars, interpolation, conditionals, assertions
name = Alice
count = 3
@echo "Hello "$name" ("$count$items")"
@if (@not @false) @and ($count @eq 3)
    @assert $count @gt 2
    @echo verified
@else
    @echo failed
@end
"""

_STITCH_CTRL_2 = """\
# Arrays and builtin whitespace variables
items = (@array alpha beta gamma)
@assert (@len $items) @eq 3
@push items delta
@echo (@index items 0)$sp(@index items 3)
popped = (@pop items)
@echo popped=$popped len=(@len $items)
@echolines @expand.items
"""

_STITCH_CTRL_3 = """\
# @while loop with @continue/@break and inline (@echo)
i = 0
@while $i @lt 5
    @if $i @eq 0
        i = 1
        @continue
    @end
    @if $i @eq 3
        @break
    @end
    msg = (@echo step:$i)
    @echo $msg
    @if $i @eq 1
        i = 2
    @elif $i @eq 2
        i = 3
    @end
@end
"""

_STITCH_CTRL_4 = """\
# WYSIWYG strings, @X escapes, multiline '''...'''
@echo @$foo @#hash @"quote@"@'tick@' @(x@)
@echo ''mix "q" and 't'''
@echo '''
line1
line2
'''
"""


_FLANNEL_CTRL_1 = """\
function fib(n) {
    var a, b;
    if (n <= 1) {
        a = n;
    } else {
        a = fib(n - 1) + fib(n - 2);
    }
    a;
}

function main() {
    var i = 0;
    while (i < 7) {
        print(fib(i), " ");
        i = i + 1;
    }
    print("\\n");
}
"""

_FLANNEL_CTRL_2 = """\
function apply_twice(f, v) {
    f(f(v));
}

function main() {
    function bump(x) {
        bias = bias + 1;
        x + bias;
    }
    var bias = 10;
    var out = apply_twice(bump, 5);
    print("out=", out, " bias=", bias, "\\n");
}
"""

_FLANNEL_CTRL_3 = """\
function main() {
    var arr = array(4);
    var i = 0;
    var sum = 0;
    do {
        arr[i] = (i + 1) * 3;
        i = i + 1;
    } while (i < 4);
    i = 0;
    while (i < 4) {
        if ((arr[i] % 2 == 0) || !(i < 2)) {
            sum = sum + arr[i];
        }
        i = i + 1;
    }
    print(sum, " ", 17 / 5, "\\n");
}
"""

_FLANNEL_CTRL_4 = """\
var global_tag = "fln";

function unused_first() {
    print("WRONG\\n");
}

function run_last() {
    /* block comment */
    // line comment
    var ok = true && !false;
    print(global_tag, ":", ok, "\\n");
}
"""


SPECS = {
    'emailang84043': (
        'Emailang',
        'Email-driven esolang (servers, regex user handlers, mail >, @content/@sender, <io@std.com> print/println) / CPython WASI',
        'https://github.com/Jellonator/Emailang',
        [
            (
                _EMAILANG_CTRL_1,
                'Received mail: Have a great day!\n'
                'Received classified information!\n'
                'Received mail: How was your weekend?\n',
            ),
            (
                _EMAILANG_CTRL_2,
                '<alice@alpha.net> got reply:pong from <bob@beta.org> -> 42\n',
            ),
            (
                _EMAILANG_CTRL_3,
                '[ warn:7 ] disk\n[ err:99 ] halt\n',
            ),
            (
                _EMAILANG_CTRL_4,
                'log vip\nVIP: gold (a, b)\n\n',
            ),
        ],
        [
            '("println", "hi") > <ghost@missing.com>;\n',
            '!<user@noserver.com>;\n',
            '!s.com;\n!<u@s.com>{"[unclosed"{};};\n',
        ],
    ),
    'xiric84043': (
        'Xiric',
        'Dynamically-typed imperative/functional language (set, +=, if/elif/else/end, for/while, define..->, closures, lists, print) / CPython WASI',
        'https://github.com/jai-git4208/Xiric',
        [
            (_XIRIC_CTRL_1, '0\n1\n1\n2\n3\n5\n8\n'),
            (_XIRIC_CTRL_2, '36\n3\n2\n64\neq36\n'),
            (_XIRIC_CTRL_3, '["HELLO", "WORLD"]\nHELLO-WORLD\nHello Xiric\n2\n4\n10\n'),
            (_XIRIC_CTRL_4, '16\ntrue\n45\n'),
        ],
        [
            'print(10 / 0)\n',
            'print(missing_var)\n',
            'if true do print(1)\n',
        ],
    ),
    'stitch84043': (
        'stitch',
        'Shell-oriented scripting language (@echo, WYSIWYG/multiline strings, $var, @array/@expand, @if/@while, inline (...)) / CPython WASI',
        'https://github.com/stitchlang/stitch',
        [
            (_STITCH_CTRL_1, 'Hello Alice (3items)\nverified\n'),
            (_STITCH_CTRL_2, 'alpha delta\npopped=delta len=3\nalpha\nbeta\ngamma\n'),
            (_STITCH_CTRL_3, 'step:1\nstep:2\n'),
            (_STITCH_CTRL_4, '$foo #hash "quote"\'tick\' (x)\nmix "q" and \'t\'\nline1\nline2\n\n'),
        ],
        [
            '@echo "foo""bar"\n',
            '@true @and @false\n',
            'arr = (@array x y)\n@echo $arr\n',
        ],
    ),
    'flannel84043': (
        'flannel',
        'C-style dynamic language (var, function, first-class closures, last-stmt return, last-fn entry, if/else, while/do, array, print) / CPython WASI',
        'https://github.com/EdwardSkoviak/flannel',
        [
            (_FLANNEL_CTRL_1, '0 1 1 2 3 5 8 \n'),
            (_FLANNEL_CTRL_2, 'out=28 bias=12\n'),
            (_FLANNEL_CTRL_3, '27 3\n'),
            (_FLANNEL_CTRL_4, 'fln:true\n'),
        ],
        [
            'function main(x) { print(x); }\n',
            'function main() { print(1 / 0); }\n',
            'function main() { undeclared = 5; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84043a.py', k], tests, ref)
