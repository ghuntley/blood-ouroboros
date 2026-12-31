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


def emit_nebulang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'nebulang86008')


def emit_miniasm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'mov out "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nio out\n'
    return _make_source(raw, prog, 'miniasm86008')


wrap = {
    'nebulang86008': emit_nebulang,
    'miniasm86008': emit_miniasm,
}


# --- Positive controls & negative checks ---

_NEBULANG_CTRL_1 = """\
// Recursive factorial with nested helper function
fun fact(n: int) = {
    fun f(n: int, acc: int): int = {
        if (n == 0) acc else {
            f(n - 1, n * acc)
        }
    }
    f(n, 1);
}
fact(6)
"""

_NEBULANG_CTRL_2 = """\
/* Count primes up to 100 using for-loop and early return */
fun is_prime(n: int) = {
    if (n < 2) return false;
    for (d = 2; d < n; d += 1) {
        if (n % d == 0) return false;
    }
    true
}

let primes = 0;
for (i = 0; i <= 100; i += 1) {
    if (is_prime(i)) primes += 1;
}
primes
"""

_NEBULANG_CTRL_3 = """\
// Mutually recursive functions mutating enclosing variable
let x = 0;
bar(10);
fun bar(n: int): unit = {
    x += 1;
    if (n > 0) baz(n);
}
fun baz(n: int): unit = {
    x += n;
    if (n > 0) bar(n - 1);
}
x
"""

_NEBULANG_CTRL_4 = """\
// Arrays, [n of tmpl], break, continue, and char+char/string concatenation
let grid = [3 of [3 of "A"]];
grid[1][2] = "Z";
let sum = 0;
for (k = 0; k < 10; k += 1) {
    if (k % 2 == 0) continue;
    if (k > 7) break;
    sum += k;
}
'o' + 'k' + ":" + grid[0][2] + grid[1][2] + ":" + sum
"""

_MINIASM_CTRL_1 = """\
;; Factorial via procedure, local label call, and conditional jump
f! (num n) -> num:
    num a: 1
    call _
    ret &a
_:
    mul a &n
    dec n
    cmp &n 1
    jg _
end

f! 6
print &ax
"""

_MINIASM_CTRL_2 = """\
;; User-defined print procedure and out register
print (str s):
    mov out &s
    io out
end

print "hello world!"
"""

_MINIASM_CTRL_3 = """\
;; Countdown loop with str conversion and string concatenation
countdown (num n):
    num cur : &n
    jmp step
step:
    str &cur
    mov out &ax
    add out ','
    io out
    dec cur
    cmp &cur 0
    jg step
    mov out "go"
    io out
end

countdown 4
"""

_MINIASM_CTRL_4 = """\
;; Stack push/pop and arithmetic expressions
num acc: 10
push &acc
push 5
pop R0
pop R1
add R1 &R0
mul R1 3
print &R1
"""


SPECS = {
    'nebulang86008': (
        'nebulang',
        'Nebulang statically-typed lexically-scoped expression language (fun/let/if/loop/while/for/arrays/closures) / CPython WASI',
        'https://github.com/JENebel/nebulang',
        [
            (_NEBULANG_CTRL_1, '720'),
            (_NEBULANG_CTRL_2, '25'),
            (_NEBULANG_CTRL_3, '66'),
            (_NEBULANG_CTRL_4, 'ok:AZ:16'),
        ],
        [
            'let x = 10; x = "wrong"\n',
            'if (42) 1 else 2\n',
            'break\n',
        ],
    ),
    'miniasm86008': (
        'miniasm',
        'MiniASM assembly-style scripting language (procedures, local labels, num/str/var, &deref, mov/add/sub/mul/cmp/jg/call/ret/io) / CPython WASI',
        'https://github.com/stillwwater/miniasm',
        [
            (_MINIASM_CTRL_1, '720\n'),
            (_MINIASM_CTRL_2, 'hello world!'),
            (_MINIASM_CTRL_3, '4,3,2,1,go'),
            (_MINIASM_CTRL_4, '45\n'),
        ],
        [
            'unknown_opcode 1 2\n',
            'f! (num n):\n    mov out &n\n',
            'mov out &undefined_var\nio out\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86008a.py', k], tests, ref)
