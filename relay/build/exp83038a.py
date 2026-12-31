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


def emit_boson(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '", "")\n'
    return _make_source(raw, prog, 'boson83038')


wrap = {
    'boson83038': emit_boson,
}


# --- Positive controls & negative checks ---

_BOSON_CTRL_1 = """\
# For-to loop, reassignment ($), and multi-line/recursive functions
assign sum = 0
assign fact = 1
for i = 1 to 6 then
  $fact = fact * i
  $sum = sum + i
end
print(fact, ",")
print(sum, "nl")

func rfact(n)
  if n <= 1 then
    return 1
  else
    return n * rfact(n - 1)
  end
end
print("rfact={ rfact }:", "")
assign val = rfact(6)
print("val={ val }", "nl")
"""

_BOSON_CTRL_2 = """\
# Lists, @ indexing, +, -, *, append, pop, extend, len, type predicates
assign l1 = [1, 2, 3, 4, 5]
append(l1, 6)
pop(l1, 3)
assign l2 = [7, 8]
l1 * l2
l1 + 9
l1 - 2
print(l1 @ 0, ":")
print(l1 @ 4, ":")
print(len(l1), ":")
print(is_list(l1), ":")
print(is_str("hi"), ":")
print(is_func(func(a, b) -> return a + b), "nl")
"""

_BOSON_CTRL_3 = """\
# Single-line arrow & anonymous functions, while, break, continue, step loop
assign add_fn = func(a, b) -> return a + b
print(add_fn, "nl")
print(add_fn(19, 23), "nl")

for i = 1 to 10 step 2 then
  if i == 5 then
    continue
  elif i == 9 then
    break
  end
  print(i, ",")
end
print("done", "nl")

assign k = 0
assign acc = 0
while k < 5 then
  $k = k + 1
  if k == 3 then
    continue
  end
  $acc = acc + k
end
print(acc, "nl")
"""

_BOSON_CTRL_4 = """\
# Arithmetic, power, bitwise, relational, logical, string concat & interpolation
assign num = 5
assign msg = "The number is : " + "{ num } / { missing }"
print(msg, "nl")
assign bits = (6 & 3) | (1 ^ 3)
print(bits, ":")
print(~0, ":")
print(2 ** 5, ":")
print(17 % 5, ":")
if not (1 > 2) and (3 <= 3 or 4 == 5) then
  print("ok", "nl")
end
"""


SPECS = {
    'boson83038': (
        'Boson',
        'Boson dynamically typed imperative/functional language (assign/$var=, func ->/end, if/elif/else/end, for-to-step/while, lists @/+/-/*, { var } interpolation, print) / CPython WASI',
        'https://github.com/praneshkumar360/Boson',
        [
            (_BOSON_CTRL_1, '120,15\nrfact=<function rfact>:val=720\n'),
            (_BOSON_CTRL_2, '1:7:7:true:true:true\n'),
            (_BOSON_CTRL_3, '<anonymous function>\n42\n1,3,7,done\n12\n'),
            (_BOSON_CTRL_4, 'The number is : 5 / { missing }\n2:-1:32:2:ok\n'),
        ],
        [
            '$missing = 10\nprint(missing, "nl")\n',
            'assign x = 10\nprint(y, "nl")\n',
            'if 1 < 2 then\nprint("unclosed", "nl")\n',
            'print("only_one_arg")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83038a.py', k], tests, ref)
