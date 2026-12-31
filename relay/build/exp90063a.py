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


def _escape_kronyn_str(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        else:
            out.append(c)
    return ''.join(out)


def _needs_char_concat(s):
    return any((ord(c) < 32 and c not in '\n\t') or ord(c) == 127 for c in s)


def _kronyn_chunks(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if (o < 32 and c not in '\n\t') or o == 127:
            if buf:
                parts.append('"' + _escape_kronyn_str(''.join(buf)) + '"')
                buf = []
            parts.append(f'[char {o}]')
        else:
            buf.append(c)
    if buf or not parts:
        parts.append('"' + _escape_kronyn_str(''.join(buf)) + '"')
    return parts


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


def emit_kronyn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if not _needs_char_concat(left) and not _needs_char_concat(right):
        prog = 'write "' + _escape_kronyn_str(left) + D + _escape_kronyn_str(right) + '"\n'
    else:
        lchunks = _kronyn_chunks(left)
        rchunks = _kronyn_chunks(right)
        if lchunks[-1].startswith('"') and rchunks[0].startswith('"'):
            merged = lchunks[-1][:-1] + D + rchunks[0][1:]
            parts = lchunks[:-1] + [merged] + rchunks[1:]
        else:
            parts = lchunks + ['"' + D + '"'] + rchunks
        expr = parts[0] if len(parts) == 1 else '[' + ' .. '.join(parts) + ']'
        prog = 'write ' + expr + '\n'
    return _make_source(raw, prog, 'kronyn90063')


wrap = {
    'kronyn90063': emit_kronyn,
}


_KRONYN_CTRL_1 = """\
# Recursion and dot-chaining
define double fn(self) {
    return [$self * 2]
}
define fib_rec fn(self) {
    if [$self == 0] {return 0}
    elif [$self == 1] {return 1}
    else {return [[$self - 1].fib_rec() + [$self - 2].fib_rec()]}
}
writeln 5.double().double()
writeln 0.fib_rec()
writeln 5.fib_rec()
writeln 10.fib_rec()
"""

_KRONYN_CTRL_2 = """\
# String reversal, loop/break, and string builtins
define rev_str fn(self) {
    set result ""
    set i [$self.len() - 1]
    loop {
        if [$i < 0] {break}
        set result [$result .. $self.index($i)]
        set i [$i - 1]
    }
    return $result
}
writeln "hello".rev_str()
set s "  Kronyn Lang  "
writeln [$s.trim().toUpper()]
writeln ["abc123".contains("123")]
writeln ["false" && 1]
writeln ["" || "ok"]
"""

_KRONYN_CTRL_3 = """\
# RTAs (@typecheck, @tailcallopt), try/some/none options, and scope isolation
@typecheck
@tailcallopt
define sum_to proc(n: int, acc: int): int {
    if [$n <= 0] {return $acc}
    return [sum_to [$n - 1] [$acc + $n]]
}
writeln [sum_to 2500 0]

define safe_div proc(a: int, b: int): option {
    if [$b == 0] {return [none]}
    return [some [$a / $b]]
}
set ok [safe_div 42 6]
set bad [safe_div 42 0]
writeln [$ok.unwrap()]
writeln [$bad.unwrapOr(-1)]

set leaked "outer"
define mutate proc() {
    set leaked "inner"
}
mutate
writeln $leaked

set res [try {set x [10 / 0]}]
writeln [$res.none?()]
writeln $errkind
"""

_KRONYN_CTRL_4 = """\
# Lists, filter/map, syscalls, and evolve
define is_big fn(x) {
    return [$x > 2]
}
define inc fn(x) {
    return [$x + 10]
}
set nums [list 1 2 3 4]
set big [$nums.filter(is_big)]
set mapped [$big.map(inc)]
writeln [$mapped.count()]
writeln [$mapped.first()]
writeln [$mapped.last()]
syscall io.output "sysc:"
syscall io.outputln ["A" .. "B"]
evolve "set dyn 77"
writeln [$dyn + 23]
"""


SPECS = {
    'kronyn90063': (
        'Kronyn',
        'Kronyn extensible Tcl/MORRIS-inspired interpreted language (literal strings, [...] sub-expressions, {...} blocks, $var, proc/fn dot-chaining, loop/while/if, try/some/none, RTAs, syscall io, write/writeln) / CPython WASI',
        'https://github.com/LambdaPhi-Foundation/Kronyn',
        [
            (_KRONYN_CTRL_1, '20\n0\n5\n55\n'),
            (_KRONYN_CTRL_2, 'olleh\nKRONYN LANG\ntrue\n1\n1\n'),
            (_KRONYN_CTRL_3, '3126250\n7\n-1\nouter\n1\ndivision\n'),
            (_KRONYN_CTRL_4, '2\n13\n14\nsysc:AB\n100\n'),
        ],
        [
            '@unknown_rta\ndefine f proc() { writeln 1 }\n',
            '@typecheck\ndefine f proc(x: int): int { return $x }\nwriteln [f "bad"]\n',
            'set o [none]\nwriteln [$o.unwrap()]\n',
            'writeln $missing_var\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90063a.py', k], tests, ref)
