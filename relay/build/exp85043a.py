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


def emit_schi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'schi85043')


def emit_langlite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LangLite wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'langlite85043')


wrap = {
    'schi85043': emit_schi,
    'langlite85043': emit_langlite,
}


# --- Positive controls & negative checks ---

_SCHI_CTRL_1 = """\
# Fibonacci loop with do/while, if/else, stop, and comma expressions
lim = 20
a = 1, b = 0, c = 0
do
    c = a + b
    if c < lim
        write c, " "
        a = b, b = c
    else
        stop
while 1
write "\\n"
"""

_SCHI_CTRL_2 = """\
# Arithmetic, bitwise, shifts, increment/decrement, and while loop
x = 3
y = 2 ** 4 + 7 // 2 - 1
x++
y += x
write "y=", y, ",bits=", (12 & 10) | (5 ^ 3), ",sh=", (3 << 2) >> 1, "\\n"
i = 0, sum = 0
while i < 5 && !(i == 4)
    sum += ++i
write "sum=", sum, "\\n"
"""

_SCHI_CTRL_3 = """\
# Labels, call/ret subroutine, and jump
acc = 1
n = 5
call fact_sub
write "fact=", acc, "\\n"
jump done

fact_sub:
if n <= 1
    ret
acc *= n
n--
jump fact_sub

done:
write "ok\\n"
"""

_SCHI_CTRL_4 = """\
# Arrays (alloc/free), math functions, and stack builtins
alloc arr[4]
i = 0
while i < 4
    arr[i] = (i + 1) * 10
    i++
arr[2] += 5
pushS(arr[0])
pushS(arr[2])
top_val = topS()
popped = popS()
write "arr=", arr[2], ",top=", top_val, ",pop=", popped, ",empty=", emptyS(), ",sq=", floor(sqrt(50)), "\\n"
free arr
"""

_LANGLITE_CTRL_1 = """\
// README example with functions, arrays, if/else, while, and builtins
let add = fn(a, b) { a + b };
let list = [1, 2, 3];
if add(1, 2) > 2 { print("yes", list[0]) } else { print("no") }
while len(list) < 5 { push(list, 0) }
print(list, str(len(list)))
"""

_LANGLITE_CTRL_2 = """\
// First-class closures capturing mutable state
let makeCounter = fn(start) {
    let count = start;
    fn(step) {
        count = count + step;
        count
    }
};
let c1 = makeCounter(10);
let c2 = makeCounter(100);
print(c1(5), c1(2), c2(10))
"""

_LANGLITE_CTRL_3 = """\
// Recursion, else-if chain, boolean logic, and null
let fact = fn(n) {
    if n <= 1 { 1 } else { n * fact(n - 1) }
};
let r = fact(6);
let flag = true;
if r < 100 || !flag {
    print("low")
} else if r == 720 && flag != false {
    print("exact", r, null)
} else {
    print("other")
}
"""

_LANGLITE_CTRL_4 = """\
// String concatenation, indexing, and modulo arithmetic
let words = ["Lang", "Lite"];
let name = words[0] + words[1];
let i = 0;
let sum = 0;
while i < 6 {
    if i % 2 == 0 {
        sum = sum + i
    }
    i = i + 1
}
print(name, name[4], sum)
"""


SPECS = {
    'schi85043': (
        'schi',
        'Schi indentation-structured imperative language (write/read, comma exprs, if/else, while, do..while, stop, label:/jump/call/ret, alloc/free, # comments) / CPython WASI',
        'https://github.com/xirpoh/schi',
        [
            (_SCHI_CTRL_1, '1 1 2 3 5 8 13 \n'),
            (_SCHI_CTRL_2, 'y=22,bits=14,sh=6\nsum=10\n'),
            (_SCHI_CTRL_3, 'fact=120\nok\n'),
            (_SCHI_CTRL_4, 'arr=35,top=35,pop=35,empty=0,sq=7\n'),
        ],
        [
            'if 1 == 1 write "bad"\n',
            'if x = 1\n    write x\n',
            'write unknown_var\n',
        ],
    ),
    'langlite85043': (
        'LangLite',
        'LangLite dynamically-typed imperative/functional language (let, fn closures, implicit last-value return, if/else, while, arrays, print/len/push/str, // comments) / CPython WASI',
        'https://github.com/theadhidevsuneesh-prog/LangLite',
        [
            (_LANGLITE_CTRL_1, 'yes 1\n[1, 2, 3, 0, 0] 5\n'),
            (_LANGLITE_CTRL_2, '15 17 110\n'),
            (_LANGLITE_CTRL_3, 'exact 720 null\n'),
            (_LANGLITE_CTRL_4, 'LangLite L 6\n'),
        ],
        [
            'print(missing_var)\n',
            'let x = "unterminated\n',
            'while true { let a = 1 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85043a.py', k], tests, ref)
