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


def emit_kumo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kumo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '[kumo v001]\n'
        '  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '[kumo]\n'
    )
    return _make_source(raw, prog, 'kumo83024')


wrap = {
    'kumo83024': emit_kumo,
}


# --- Positive controls & negative checks ---

_KUMO_CTRL_1 = """\
# 64-bit integer arithmetic inside 3-space indented [kumo v001] block
[kumo v001]
   x = 1234567890
   y = x + 987654321
   z = x + y
   print(z)
[kumo]
"""

_KUMO_CTRL_2 = """\
# Isolated versioned blocks (2-space vs 4-space indent) + f-strings + type()
[kumo v001]
  a = 42
  b = 3.5
  print(f"b1:{a}:{type(a)}:{b}:{type(b)}")
[kumo]

[kumo v001]
    a = 'hello'
    print(f"b2:{a}:{type(a)}")
[kumo]
"""

_KUMO_CTRL_3 = """\
# Lists, indexing, item assignment, concatenation, and len/type
[kumo v001]
   nums = [10, 20, 30]
   nums[1] = nums[0] + nums[2]
   more = nums + [99]
   print(more[1], len(more), type(more))
[kumo]
"""

_KUMO_CTRL_4 = """\
# Ordered dicts preserving insertion order, lookup, update, and nested f-string exprs
[kumo v001]
  cfg = {"alpha": 7, "beta": 11, "gamma": 19}
  cfg["beta"] = cfg["alpha"] * cfg["gamma"]
  print(cfg)
  print(f"sum={cfg['alpha'] + cfg['beta']} len={len(cfg)} kind={type(cfg)}")
[kumo]
"""


SPECS = {
    'kumo83024': (
        'kumo',
        'Kumo v001 versioned isolated-block ([kumo v001]...[kumo]) indentation language (i64/f64/lists/ordered dicts/f-strings/type/len/print) / CPython WASI',
        'https://github.com/O-O1112/kumo',
        [
            (_KUMO_CTRL_1, '3456790101\n'),
            (_KUMO_CTRL_2, 'b1:42:int:3.5:float\nb2:hello:str\n'),
            (_KUMO_CTRL_3, '40 4 list\n'),
            (_KUMO_CTRL_4, "{'alpha': 7, 'beta': 133, 'gamma': 19}\nsum=140 len=3 kind=dict\n"),
        ],
        [
            '[kumo v001]\n  secret = 99\n[kumo]\n[kumo v001]\n  print(secret)\n[kumo]\n',
            '[kumo v002]\n  print(1)\n[kumo]\n',
            '[kumo v001]\n   x = 1\n  print(x)\n[kumo]\n',
            '[kumo v001]\n  print(123)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83024a.py', k], tests, ref)
