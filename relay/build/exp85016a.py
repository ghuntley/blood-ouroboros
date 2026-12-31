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


def emit_reflex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'result = "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'reflex85016')


def emit_guardscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GuardScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'show("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'guard85016')


def emit_edulang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('EduLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'START\n'
        '    PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'END\n'
    )
    return _make_source(raw, prog, 'edulang85016')


wrap = {
    'reflex85016': emit_reflex,
    'guard85016': emit_guardscript,
    'edulang85016': emit_edulang,
}


# --- Positive controls & negative checks ---

_REFLEX_CTRL_1 = """\
# Blocks, lazy overriding, and parent scope lookup (^)
a = {
  b = {
    c = ^.d
  }
  d = 4
  e = 5
  x = {
    z = 3
    y = {
      A = ^.^.d
      B = ^.z
    }
  }
}
h = 7
result = a.b.c.str + ":" + a[d=e].b.c.str + ":" + a.x[z=^.h].y.B.str + ":" + a.x.y.A.str
"""

_REFLEX_CTRL_2 = """\
# Smallest prime factor via @ override and .select / ternary
factor = {
  f = 2
  next_result = @(f=f + 1)!
  result = x % f ? next_result : f
}
result = factor[x=533]!
"""

_REFLEX_CTRL_3 = """\
# Eager Fibonacci sequence using := and ^.next
Fib = {
  a = 1
  b = 1
  next = @(a:=b b:=a + b)
  after = {
    result = n ? ^.next.after(n:=n - 1)! : ^
  }
}
result = Fib.after[n=7]!.b
"""

_REFLEX_CTRL_4 = """\
# Prime factorization string builder and ^^ scope climbing
outer_tag = "F="
factors = {
  input = x
  f = 2
  result_if_not_divisible = @(f:=f + 1)!
  result_if_divisible = @(x:=input / f, f=2)!
  is_prime = f == input
  is_not_divisible = input % f
  inner = {
    prefix = ^^.outer_tag
  }
  result = is_prime
    ? x.str
    : is_not_divisible
      ? result_if_not_divisible
      : f.str + " " + result_if_divisible
}
result = factors(x=246).inner.prefix + factors(x=246)!
"""


_GUARDSCRIPT_CTRL_1 = """\
// Rule definition and match() malware indicator check
str:file_name = "ryuk_dropper.exe"
rule:rules_ryuk {
  str:a = ".php?",
  str:b = "uid=",
  str:c = "&uname=",
}
str:payload = "GET /gate.php?uid=42&uname=root"
if match(file_name, rules_ryuk) {
  show("Arquivo suspeito")
} else {
  if match(payload, rules_ryuk) {
    show("Payload suspeito")
  } else {
    show("Arquivo normal")
  }
}
"""

_GUARDSCRIPT_CTRL_2 = """\
// foreach loop and conditional accumulation
int:sum = 0
int:port = 0
foreach p = 1 to limit = 6 {
  port = port + 1
  if (port > 2) && !(port == 5) {
    sum = sum + port
  }
}
show(sum)
"""

_GUARDSCRIPT_CTRL_3 = """\
// while loop with arithmetic and boolean || / && operators
int:n = 1
int:acc = 1
while n < 6 {
  if (n == 2) || (n == 4) {
    acc = acc * n
  } else {
    acc = acc + n
  }
  n = n + 1
}
show(acc)
"""

_GUARDSCRIPT_CTRL_4 = """\
// Integer arithmetic precedence, unary minus, and string concatenation
int:a = 10
int:b = -3
int:c = (a - b) * 2 + 12 / 4
show("val=" + c)
"""


_EDULANG_CTRL_1 = """\
# Conditional grading with LET, IF/ELSE/END IF, and PRINT
START
    LET age = 20
    IF age >= 18 THEN
        PRINT "adult"
    ELSE
        PRINT "minor"
    END IF
END
"""

_EDULANG_CTRL_2 = """\
# WHILE loop, SET assignment, and modulo arithmetic
START
    LET i = 1
    LET sum = 0
    WHILE i <= 10 DO
        IF i % 2 == 0 THEN
            SET sum = sum + i * 3
        ELSE
            SET sum = sum + i
        END IF
        SET i = i + 1
    END WHILE
    PRINT sum
END
"""

_EDULANG_CTRL_3 = """\
# Decimal arithmetic, negative numbers, and comparisons
START
    LET price = 12.5
    LET qty = 4
    LET total = price * qty - 5.0
    PRINT total
    PRINT total > 40.0
END
"""

_EDULANG_CTRL_4 = """\
# String concatenation and boolean equality
START
    LET prefix = "ok:"
    LET suffix = "done"
    LET flag = (15 / 4) == 3
    IF flag == true THEN
        PRINT prefix + suffix
    END IF
END
"""


SPECS = {
    'reflex85016': (
        'reflex',
        'Prototype-based lazy/eager object-patching language with blocks, overrides, ^/^^/@/!, and ternary / CPython WASI',
        'https://github.com/unixpickle/reflex',
        [
            (_REFLEX_CTRL_1, '4:5:7:4'),
            (_REFLEX_CTRL_2, '13'),
            (_REFLEX_CTRL_3, '34'),
            (_REFLEX_CTRL_4, 'F=2 3 41'),
        ],
        [
            'a = 1\n',
            'a = { x = x }\nresult = a.x\n',
            'result = ^.missing\n',
            'result = 10 / 0\n',
        ],
    ),
    'guard85016': (
        'GuardScript',
        'Cybersecurity-oriented imperative language (int/str, rule, match, if/else, while, foreach, show) / CPython WASI',
        'https://github.com/matheus-1618/GuardScript',
        [
            (_GUARDSCRIPT_CTRL_1, 'Payload suspeito\n'),
            (_GUARDSCRIPT_CTRL_2, '13\n'),
            (_GUARDSCRIPT_CTRL_3, '33\n'),
            (_GUARDSCRIPT_CTRL_4, 'val=29\n'),
        ],
        [
            'int:x = "wrong"\n',
            'missing = 5\n',
            'show(10 / 0)\n',
        ],
    ),
    'edulang85016': (
        'edulang-compiler',
        'Educational statically-checked imperative language (START..END, LET, SET, IF/THEN/ELSE, WHILE/DO, PRINT) / CPython WASI',
        'https://github.com/Teddy-Ndonga/edulang-compiler',
        [
            (_EDULANG_CTRL_1, 'adult\n'),
            (_EDULANG_CTRL_2, '115\n'),
            (_EDULANG_CTRL_3, '45.0\ntrue\n'),
            (_EDULANG_CTRL_4, 'ok:done\n'),
        ],
        [
            'START\n    LET x = 5\n    SET x = 3.5\nEND\n',
            'START\n    SET undeclared = 1\nEND\n',
            'LET missing_start = 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85016a.py', k], tests, ref)
