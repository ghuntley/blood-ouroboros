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


def emit_flitz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '", end="")\n'
    return _make_source(raw, prog, 'flitz87002')


def emit_slj(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'natisni!("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'slj87002')


wrap = {
    'flitz87002': emit_flitz,
    'slj87002': emit_slj,
}


# --- Positive controls & negative checks ---

_FLITZ_CTRL_1 = """\
/use math
# Math directive and built-ins
r = sqrt(81)
p = floor(math.pi * 100)
w = int(pow(2, 5))
nums = [abs(-7), min(9, 4), max(3, 12)]
print(int(r), p, w, sum(nums), 17 // 5, 2 ** 4)
"""

_FLITZ_CTRL_2 = """\
# Functions, recursion, lists, for-range, and if/elif/else
def fact(n):
    if n <= 1:
        return 1
    elif n == 2:
        return 2
    else:
        return n * fact(n - 1)

values = [1, 2, 3]
for k in range(4, 7):
    values.append(fact(k))
print(len(values), sum(values), values[5])
"""

_FLITZ_CTRL_3 = """\
# Dictionaries, while loop with break/continue, ternary, and keyword print
points = {"x": 3, "y": 7}
points["x"] = 25
i = 0
acc = 0
while i < 10:
    i += 1
    if i % 2 == 0:
        continue
    if i > 7:
        break
    acc += i
tag = "ok" if (acc == 16 and not False) else "bad"
print(points["x"], points["y"], acc, tag, sep="|", end="!\n")
"""

_FLITZ_CTRL_4 = """\
/use sys
# /use sys exit behavior
def greet(who):
    return "hi-" + who

print(greet("flitz"))
sys.exit(0)
print("unreachable")
"""

_SLJ_CTRL_1 = """\
# Variables, constants, references, and type casts
naj a = 13
spr b = 4
naj ra = @b
ra@ = 7
spr d = 29.0
d += 13 kot real
spr ch = (65 + 2) kot znak
spr code = '0' kot celo
natisni!("a=", a, " b=", b, " d=", d, " ch=", ch, " z=", code, "\n")
"""

_SLJ_CTRL_2 = """\
# Recursive function, dokler loop, booleans, and bitwise operations
funkcija faktoriela(n: celo) -> celo {
    spr res = 1
    spr k = n
    dokler k > 1 {
        res *= k
        k -= 1
    }
    vrni res
}

spr ok = resnica
ok = ok && !(!resnica)
spr bits = (1 << 4) | 3
bits ^= 5
natisni!("6!=", faktoriela(6), " bits=", bits, " ok=", ok, "\n")
"""

_SLJ_CTRL_3 = """\
# Fixed-size arrays, za loop, array references, and function overloading
funkcija vsota_in_sled(seznam: @[celo], dolz: celo, vsota: @celo) {
    za i = 0, i < dolz, i += 1 {
        vsota@ += seznam[i]
    }
}

funkcija izpis(v: celo) {
    natisni!(v)
}

funkcija izpis(c: znak) {
    natisni!(c)
}

spr podatki: [celo; 5]
za i = 0, i < 5, i += 1 {
    podatki[i] = (i + 1) * 3
}
spr skupaj = 0
vsota_in_sled(@podatki, 5, @skupaj)
izpis!(skupaj, ':', podatki[4], '\n')
"""

_SLJ_CTRL_4 = """\
# Custom overloaded natisni(celo) and arithmetic
funkcija natisni(st: celo) {
    spr t = st
    spr rev = 0
    spr digits = 0
    dokler t > 0 {
        rev = rev * 10 + (t % 10)
        t = t / 10
        digits += 1
    }
    dokler digits > 0 {
        natisni(((rev % 10) + ('0' kot celo)) kot znak)
        rev = rev / 10
        digits -= 1
    }
}

natisni!("num=", 12040, "\n")
"""


SPECS = {
    'flitz87002': (
        'Flitz_Lang',
        'Flitz Python-like AOT/dynamic language (/use math|/use sys directives, def/return, if/elif/else, for/range, while, lists, dicts, print) / CPython WASI',
        'https://github.com/SoelDrozdz/Flitz_Lang',
        [
            (_FLITZ_CTRL_1, '9 314 32 23 3 16\n'),
            (_FLITZ_CTRL_2, '6 870 720\n'),
            (_FLITZ_CTRL_3, '25|7|16|ok!\n'),
            (_FLITZ_CTRL_4, 'hi-flitz\n'),
        ],
        [
            'print(sqrt(9))\n',
            '/use unknown_ext\nprint(1)\n',
            'import os\nprint(1)\n',
            'print(undefined_name)\n',
        ],
    ),
    'slj87002': (
        'slj',
        'SLJ statically-typed Slovenian-keyword language (funkcija/vrni/spr/naj/celo/real/bool/znak/[T; N]/@ refs/kot/za/dokler/natisni! overloading/# comments) / CPython WASI',
        'https://github.com/jkenda/slj',
        [
            (_SLJ_CTRL_1, 'a=13 b=7 d=42.0 ch=C z=48\n'),
            (_SLJ_CTRL_2, '6!=720 bits=22 ok=resnica\n'),
            (_SLJ_CTRL_3, '45:15\n'),
            (_SLJ_CTRL_4, 'num=12040\n'),
        ],
        [
            'spr x = 1\nx = x + 3.0\n',
            'spr x: celo\nx = 3.14\n',
            'naj a = 13\nnaj ra = @a\nnatisni(ra)\n',
            'spr x = 1\ndokler x {\n x = 0\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87002a.py', k], tests, ref)
