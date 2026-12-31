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


def emit_dualj(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'function main() -> Unit\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'end\n'
    )
    return _make_source(raw, prog, 'dualj88034')


wrap = {
    'dualj88034': emit_dualj,
}


# --- Positive controls & negative checks ---

_DUALJ_CTRL_1 = """\
# Fibonacci using typed bindings, while loop, i++, and $"..." interpolation
function fibonacci(Int64 n) -> Int64
    Int64 a = 0, b = 1, i = 0

    while i < n
        Int64 next = a + b
        a = b
        b = next
        i++
    end

    a
end

function main() -> Unit
    println($"fibonacci(10) = {fibonacci(10)}")
end
"""

_DUALJ_CTRL_2 = """\
# Result Alternatives (? / try / handle / case)
function parseValue(Bool fail) -> Int64 ? String!
    if fail
        "bad input"
    else
        42
    end
end

function loadValue(Bool fail) -> Int64 ? String!
    try parseValue(fail)
end

function main() -> Unit
    handle loadValue(true)
    case Int64 value
        println($"ok:{value}")
    case String! err
        println($"err:{err}")
    end

    handle loadValue(false)
    case Int64 value
        println($"ok:{value}")
    case String! err
        println($"err:{err}")
    end
end
"""

_DUALJ_CTRL_3 = """\
# Deterministic left-to-right evaluation, multiline calls, compound ops, break/continue
function trace(
    String tag,
    Int64 val,
) -> Int64
    print($"[{tag}]")
    val
end

function sum_step(
    Int64 limit,
) -> Int64
    Int64 acc = 0, k = 0
    while k < 20
        k++
        if k == 2
            continue
        elseif k > limit
            break
        end
        acc += k
    end
    return acc
end

function main() -> Unit
    Int64 r = trace("L", 10) + trace("R", 32)
    Int64 neg = -5
    Int64 s = sum_step(
        5,
    )
    discard trace("D", 0)
    println($"|r={r},neg={neg},s={s}")
end
"""

_DUALJ_CTRL_4 = """\
# Exact Rational / Irrational, typestate predicates, approx, numeric separators
function main() -> Unit
    Rational q = 2 / 3
    Irrational rt = sqrt(2)
    Int64 big = 1_000_000
    Float64 sci = 1.5e2
    Float64 approx_q = approx.float64(q)
    println($"q={q}:{q.type()}:{q.istype(Rational)}")
    println($"rt={rt}:{rt.type()}:{rt.istype("Irrational")}")
    println($"big={big},sci={sci},aq={approx_q}")
end
"""


SPECS = {
    'dualj88034': (
        'DualJ',
        'DualJ statically-typed systems/scientific language (function..end, Int64/Float32/Float64/Bool/String/Unit/Rational/Irrational, typed bindings, while/if/elseif/else/break/continue/return/discard, try/handle..case..end Result Alternatives, exact Rational/Irrational & approx, .type()/.istype(), $"..." interpolation, print/println) / CPython WASI',
        'https://github.com/MingqiZhang0/DualJ',
        [
            (_DUALJ_CTRL_1, 'fibonacci(10) = 55\n'),
            (_DUALJ_CTRL_2, 'err:bad input\nok:42\n'),
            (_DUALJ_CTRL_3, '[L][R][D]|r=42,neg=-5,s=13\n'),
            (_DUALJ_CTRL_4, 'q=2/3:Rational:true\nrt=sqrt(2):Irrational:true\nbig=1000000,sci=150.0,aq=0.6666666666666666\n'),
        ],
        [
            'function main() -> Unit\n    print("unterminated\nend\n',
            'function main() -> Unit\n    Int64 x = "not an int"\nend\n',
            'function main() -> Unit\n    if true\n        println("missing end")\nend\n',
            'function fail() -> Int64 ? String!\n    "boom"\nend\nfunction main() -> Unit\n    try fail()\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88034a.py', k], tests, ref)
