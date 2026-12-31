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


def emit_niny(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'push "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\ndump\n'
    return _make_source(raw, prog, 'niny83022')


wrap = {
    'niny83022': emit_niny,
}


# --- Positive controls & negative checks ---

_NINY_CTRL_1 = """\
$ Recursive factorial macro in Niny
macro recursion do
    dup
    push -1
    add
    fact
    mult
end

macro default do
    pop
    push 1
end

macro fact do
    dup
    dup
    push 0
    ==
    swp
    push 1
    ==
    or
    not
    if do recursion else do default
end

push 5
fact
dump "\\n"
"""

_NINY_CTRL_2 = """\
$ Sum 1..6 and named memory stack + divmod
macro y do
    swp
    get 0
    add
    swp
    push -1
    add
    loop
end

macro loop do
    dup
    push 1
    ==
    not
    if do y
end

macro sum do
    push 0
    swp
    loop
    add
end

push 6
sum
dump "\\n"
memory extra
push 2
push 10
divmod
full
"""

_NINY_CTRL_3 = """\
$ Lists, insertion, indexing, flattening, and type inspection
push [1, 3]
push 4
append
push 2
push 1
insert
id 2
dump ":"
pop
flat
len
dump ":"
pop
pop
type
dump "\\n"
"""

_NINY_CTRL_4 = """\
$ Macro deletion, string concatenation, root/int/pow
macro greet do
    push "Fizz"
    push "Buzz"
    swp
    add
    dump ":"
    pop
end

greet
del greet
push 2
push 9
root
int
push 2
swp
pow
dump "\\n"
"""


SPECS = {
    'niny83022': (
        'niny',
        'Niny stack-oriented language (push/dump/full/dup/pop/swp/change/rev/len/get/memory/arithmetic/logic/types/lists/macro..do..end/if-do-else-do/del/$ comments) / CPython WASI',
        'https://github.com/bgdnrvsky/niny',
        [
            (_NINY_CTRL_1, '120\n'),
            (_NINY_CTRL_2, '21\n[5, 0]\n'),
            (_NINY_CTRL_3, '3:4:int\n'),
            (_NINY_CTRL_4, 'FizzBuzz:9\n'),
        ],
        [
            'macro foo do\n    push "ok"\n    dump\nend\ndel foo\nfoo\n',
            'push 1\nadd\n',
            'macro a do\n    macro b do\n        push 1\n    end\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83022a.py', k], tests, ref)
