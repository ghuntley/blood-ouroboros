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


# --- Wrappers ---

def emit_toy2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'proc main() :\n    --> "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\nendproc\n'
    return _make_source(raw, prog, 'toy286013')


def _stapl_is_safe(c):
    o = ord(c)
    return 32 <= o <= 126 and c not in '"%'


def _stapl_emit_literal(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        if _stapl_is_safe(s[i]):
            j = i + 1
            while j < n and _stapl_is_safe(s[j]):
                j += 1
            out.append(f'push "{s[i:j]}"\nprints\npops\n')
            i = j
        else:
            j = i + 1
            while j < n and not _stapl_is_safe(s[j]):
                j += 1
            out.append('push 0\n')
            for ch in reversed(s[i:j]):
                out.append(f'push {ord(ch)}\n')
            out.append('prints\npops\n')
            i = j
    return ''.join(out)


def emit_stapl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    i = len(left)
    while i > 0 and _stapl_is_safe(left[i - 1]):
        i -= 1
    j = 0
    while j < len(right) and _stapl_is_safe(right[j]):
        j += 1
    prog = (
        _stapl_emit_literal(left[:i])
        + 'push "' + left[i:] + D + right[:j] + '"\nprints\npops\n'
        + _stapl_emit_literal(right[j:])
        + 'ret\n'
    )
    return _make_source(raw, prog, 'stapl86013')


def emit_efun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('efun debug wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'debug "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'efun86013')


wrap = {
    'toy286013': emit_toy2,
    'stapl86013': emit_stapl,
    'efun86013': emit_efun,
}


# --- Positive & Negative Controls ---

_TOY2_CTRL_1 = """\
var
    a, b : integer;
\\
func clamp_or_step(x: integer) -> integer :
    if x > 8 then
        return 8;
    elseif x = 8 then
        return 9;
    else
        return 10;
    endif;
endfunc

proc main() :
    a ^= clamp_or_step(12);
    b ^= clamp_or_step(5);
    -->! "res=" $(a) "," $(b);
endproc
"""

_TOY2_CTRL_2 = """\
func swap_pair(x: integer, y: integer) -> integer, integer :
    return y, x;
endfunc

proc accum(delta: integer, out target: integer) :
    target ^= target + delta;
endproc

proc main() :
    var
        p, q : integer;
    \\
    p, q ^= swap_pair(10, 25);
    accum(5, @p);
    --> $(p) ":" $(q);
endproc
"""

_TOY2_CTRL_3 = """\
proc main() :
    var
        i ^= 1;
        sum ^= 0;
        msg ^= "ok";
    \\
    while i <= 5 do
        sum ^= sum + i;
        i ^= i + 1;
    endwhile;
    if !(sum <> 15) && (true || false) then
        -->! msg + "!" $(sum);
    endif;
endproc
"""

_TOY2_CTRL_4 = """\
func half_diff(a: real, b: real) -> real :
    return (a - b) / 2.0;
endfunc

proc main() :
    var
        r : real;
    \\
    r ^= half_diff(9.5, 2.5);
    --> "mid=" $(r);
endproc
"""

_STAPL_CTRL_1 = """\
% Compute (3 + 4) * 6 %
push 3
push 4
add
push 6
mul
print
ret
"""

_STAPL_CTRL_2 = """\
push 1
set acc
push 1
set i
fun loop
get i
push 5
if gt
    pop
    pop
    get acc
    print
    ret
end
pop
pop
get acc
get i
mul
set acc
get i
push 1
add
set i
call loop
"""

_STAPL_CTRL_3 = """\
stack aux
push 10
push 20
store aux
store aux
load aux
size aux
push 1
if eq
    pop
    pop
    push "ok:"
    prints
    pops
    print
end
ret
"""

_STAPL_CTRL_4 = """\
push "3.5"
stof
push 2
mul
print
push "!"
prints
pops
ret
"""

_EFUN_CTRL_1 = """\
let add = { a: Int ->
  { b: Int ->
    a + b
  }
}
let x = add(5)
debug x(2)
"""

_EFUN_CTRL_2 = """\
let multiplication = { a: Int -> b: Int ->
  a * b
}
let xf = multiplication(3)
debug xf(7)
"""

_EFUN_CTRL_3 = """\
type Object1 = object {
    let succ = { x: Int ->
        x + 1
    }
}

type Object2 = object(obj1: Object1, val num: Int) {
    let numSucc = obj1.succ(num)
}

type DataObject = object(val t1: String, val t2: Int)

let obj1 = newObject1()
let obj = newObject2(obj1, 3)
let d1 = newDataObject("Test", 0)
let d2 = newDataObject("Test", 0)
assert d1 == d2
debug obj.numSucc
debug obj.num
debug d1
"""

_EFUN_CTRL_4 = """\
let greeting = "Hello" + " " + "efun!"
let ok = (2 + 3 * 4 == 14) && !(10 < 5)
assert ok
debug greeting
"""


SPECS = {
    'toy286013': (
        'Toy2-Compiler',
        'Toy2-Compiler statically-typed procedural language (var/\\, func->endfunc, proc/out/@ref/endproc, ^=, if-elseif-else-endif, while-endwhile, -->/-->!/$(...)) / CPython WASI',
        'https://github.com/leotodisco/Toy2-Compiler',
        [
            (_TOY2_CTRL_1, 'res=8,10\n'),
            (_TOY2_CTRL_2, '30:10'),
            (_TOY2_CTRL_3, 'ok!15\n'),
            (_TOY2_CTRL_4, 'mid=3.5'),
        ],
        [
            'func missing_proc(x: integer) -> integer :\n return x;\nendfunc\n',
            'proc main() :\n var x : integer; \\\n x ^= "bad";\nendproc\n',
            'proc main() :\n --> undeclared;\nendproc\n',
        ],
    ),
    'stapl86013': (
        'Stapl',
        'Stapl stack-based language (push/pop/pops/cpy/stof/add/sub/mul/div/mod/%...%/fun/call/ret/if-eq-gt-lt-empty-end/set/get/stack/store/load/size/print/prints) / CPython WASI',
        'https://github.com/LimeThaw/Stapl',
        [
            (_STAPL_CTRL_1, '42'),
            (_STAPL_CTRL_2, '120'),
            (_STAPL_CTRL_3, 'ok:10'),
            (_STAPL_CTRL_4, '7!'),
        ],
        [
            'bogus_opcode\n',
            'push 1\npush 2\nif eq\nprint\n',
            'get missing_var\nprint\n',
        ],
    ),
    'efun86013': (
        'efun',
        'efun functional & structural-object language (let, {a: Int -> ...} closures/currying, type ... = object(...) {...}, new<Type>(...), .field, debug, assert) / CPython WASI',
        'https://github.com/SpacialCircumstances/efun',
        [
            (_EFUN_CTRL_1, '7\n'),
            (_EFUN_CTRL_2, '21\n'),
            (_EFUN_CTRL_3, '4\n3\nDataObject(t1=Test, t2=0)\n'),
            (_EFUN_CTRL_4, 'Hello efun!\n'),
        ],
        [
            'assert 1 == 2\n',
            'let f = { x: Int -> x + 1 }\ndebug f("wrong")\n',
            'debug unknown_ident\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86013a.py', k], tests, ref)
