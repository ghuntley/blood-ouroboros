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


def emit_rdn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'rdn84020')


def emit_pyhton(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pyhton wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'prrint("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pyhton84020')


def emit_coal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Coal wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'coal84020')


wrap = {
    'rdn84020': emit_rdn,
    'pyhton84020': emit_pyhton,
    'coal84020': emit_coal,
}


# --- Positive controls & negative checks ---

_RDN_CTRL_1 = """\
[* Loop, variables, constants, and if/else *]
5 limit const
1 i let
0 acc let
i limit <= cond let
cond loop
    acc i + acc set
    i 1 + i set
    i limit <= cond set
    cond
end
acc 15 = if
    "sum=" print acc print "\n" print
else
    "err\n" print
end
"""

_RDN_CTRL_2 = """\
[* Functions, early ret, modules, apply, and enums *]
MathMod module
    fact defun
        n let
        n 2 < if
            1
            ret
        end
        n n 1 - MathMod::fact call *
    end
    Nested module
        banner apply
            "ok:" print
        end
    end
end

enum ZERO const
enum ONE const
enum TWO const
reset
enum REZERO const

MathMod::Nested::banner
5 MathMod::fact call print ":" print
ONE print ":" print REZERO print "\n" print
"""

_RDN_CTRL_3 = """\
[* Lists, strings, in-place mutation, and glob match *]
(10 20 30) 1 index print "|" print
(1 2 3) 1 remove print "|" print
(1 2) 3 append len print "|" print
"hi" text let
text "!" append
text 1 remove
text print "|" print
"test5.txt" "test[0-9].txt" match print "|" print
"hello.md" "*.txt" match print "\n" print
"""

_RDN_CTRL_4 = """\
[* Stack, bitwise, boolean, and conversion ops *]
2 3 << 1 ^ print ":" print
true ! true | true & print ":" print
10 20 swap pop dup + print ":" print
2.5 type print ":" print 42 to_string print "\n" print
"""

_PYHTON_CTRL_1 = """\
# Recursive factorial and typoed keywords
deff fact(n):
    fi n <= 1:
        retrn 1
    ese:
        retrn n * fact(n - 1)
    enidf
endfnc

deff check_ok(v):
    fi v >= 100 annd nott Flase:
        retrn Truee
    ese:
        retrn Flase
    enidf
endfnc

res = fact(5)
prrint("fact=" + res + " ok=" + check_ok(res))
"""

_PYHTON_CTRL_2 = """\
# for-range, while, elif, and boolean logic
total = 0
forr i ni rangee(1, 6):
    fi i == 3:
        total = total + 10
    eliff i > 3 oor i == 1:
        total = total + i
    ese:
        total = total + 1
    enidf
endfr

k = 3
cnt = 0
whlie k > 0:
    cnt = cnt + k
    k = k - 1
endwhlie

prit("total=" + total + " cnt=" + cnt)
"""

_PYHTON_CTRL_3 = """\
# String iteration and concatenation with auto-conversion
acc = ""
forr ch ni "ab12":
    acc = acc + ch + "-"
endforr
pritn(acc + (7 * 6))
"""

_PYHTON_CTRL_4 = """\
# Arithmetic precedence and negative numbers
a = -4 + 3 * 5
b = (10 - 2) % 3
c = 9 / 2
priint(a + ":" + b + ":" + c)
"""

_COAL_CTRL_1 = """\
// Static types, inference, and if/elif/else
fn main() {
    var x = 5
    var name: string = "coal"
    var flag: bool = true
    var tag: char = 'C'
    if (x == 5 && flag) {
        println(name + ":" + tag)
    } elif (x != 5) {
        println("no")
    } else {
        println("other")
    }
}
"""

_COAL_CTRL_2 = """\
/* While loop, numeric underscores, and compound assignments */
fn main() {
    var limit = 1_000
    var i = 0
    var sum = 0
    while (i < 10) {
        i += 1
        sum += i
    }
    limit -= 900
    limit *= 2
    println(sum)
    println(limit % 70)
}
"""

_COAL_CTRL_3 = """\
fn main() {
    var acc: int
    acc = 12
    {
        var inner = 30
        acc += inner
    }
    var ok = !(acc < 40) || false
    if (ok) {
        println(acc)
    } else {
        println(0)
    }
}
"""

_COAL_CTRL_4 = """\
fn main() {
    var a: float = 2.5
    var b: int = 4
    var c = a * b - 1.5
    println(-5 + 3 * 4)
    println(c)
}
"""


SPECS = {
    'rdn84020': (
        'rdn',
        'Raden stack-based postfix language (int/double/string/bool/list, let/set/const, if/else/end, loop/end, defun/call/ret, module/open/apply/::, enum/reset, glob match, print) / CPython WASI',
        'https://github.com/abdorayden/rdn',
        [
            (_RDN_CTRL_1, 'sum=15\n'),
            (_RDN_CTRL_2, 'ok:120:1:0\n'),
            (_RDN_CTRL_3, '20|(1 3)|3|h!|true|false\n'),
            (_RDN_CTRL_4, '17:true:40:double:42\n'),
        ],
        [
            '3 limit const\n5 limit set\n',
            '+ print\n',
            'ret\n',
        ],
    ),
    'pyhton84020': (
        'pyhton',
        'Pyhton Python-inspired typo-keyword esolang (valid 1-letter doubled/missing/swapped keyword typos, def/endfunc/if/elif/else/endif/for/in/endfor/while/endwhile/return/print/range) / CPython WASI',
        'https://github.com/not-first/pyhton',
        [
            (_PYHTON_CTRL_1, 'fact=120 ok=True\n'),
            (_PYHTON_CTRL_2, 'total=21 cnt=6\n'),
            (_PYHTON_CTRL_3, 'a-b-1-2-42\n'),
            (_PYHTON_CTRL_4, '11:2:4.5\n'),
        ],
        [
            'print("must fail")\n',
            'def f():\n    retrn 1\nendfnc\n',
            'prrint(missing_var)\n',
        ],
    ),
    'coal84020': (
        'Coal',
        'Coal statically-typed imperative language (fn main(), var type annotations & inference for int/float/string/bool/char, if/elif/else, while, numeric underscores, println) / CPython WASI',
        'https://github.com/Aznos/Coal',
        [
            (_COAL_CTRL_1, 'coal:C\n'),
            (_COAL_CTRL_2, '55\n60\n'),
            (_COAL_CTRL_3, '42\n'),
            (_COAL_CTRL_4, '7\n8.5\n'),
        ],
        [
            'fn main() {\n    var x: int = "bad"\n    println(x)\n}\n',
            'fn main() {\n    var x: int\n    println(x)\n}\n',
            'fn helper() {\n    println(1)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84020a.py', k], tests, ref)
