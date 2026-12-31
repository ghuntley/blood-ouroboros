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


def emit_dragonsrcool(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'dragon main fire\n'
        '    < shoot "' + _escape_c_double(left) + D + _escape_c_double(right) + '" >\n'
        'extinguish\n'
        'end\n'
    )
    return _make_source(raw, prog, 'dragonsrcool83010')


wrap = {
    'dragonsrcool83010': emit_dragonsrcool,
}


# --- Positive controls & negative checks ---

_DRAGON_CTRL_1 = """\
dragon main fire
    < small i : 1 $ >
    < burn i eats_more 6 fire
        < small f : hatch fib [i] $ >
        < shoot i, ":", f, " " >
        < i : i + 1 $ >
    extinguish >
    < shoot "\\n" >
extinguish
dragon fib n fire
    < path n eats_more 1 here
        < return n >
    here >
    < small a : hatch fib [n - 1] $ >
    < small b : hatch fib [n - 2] $ >
    < return a + b >
extinguish
end
"""

_DRAGON_CTRL_2 = """\
dragon start fire
    < small arr (4) : 0 $ >
    < small idx : 0 $ >
    < burn idx eats 4 fire
        < arr (idx) : {idx + 1} * 2 ^ 2 $ >
        < idx : idx + 1 $ >
    extinguish >
    < shoot arr(0), ",", arr(1), ",", arr(2), ",", arr(3), "\\n" >
extinguish
end
"""

_DRAGON_CTRL_3 = """\
dragon check_all fire
    < small unset $ >
    < small s : "ok" + "!" $ >
    < shoot unset, "|", s, "|" >
    < shoot hatch classify [-3], "|" >
    < shoot hatch classify [0], "|" >
    < shoot hatch classify [12], "\\n" >
extinguish
dragon classify x fire
    < path x eats 0 here
        < return "neg" >
    here there
        < path x is 0 also 2 spits 1 here
            < return "zero" >
        here there
            < path x spits_more 10 either x is 5 here
                < return "big" >
            here there
                < return "mid" >
            there >
        there >
    there >
extinguish
end
"""

_DRAGON_CTRL_4 = """\
dragon driver fire
    < big acc : 10 $ >
    < hatch add_to_acc [5] >
    < hatch add_to_acc [7] >
    < small half : 5 / 2 $ >
    < small whole : 8 / 2 $ >
    < shoot acc, ":", half, ":", whole, "\\n" >
extinguish
dragon add_to_acc delta fire
    < acc : acc + delta $ >
extinguish
end
"""


SPECS = {
    'dragonsrcool83010': (
        'DragonsRCool',
        'DragonsRCool dragon-themed imperative language (dragon..fire..extinguish..end, big/small vars & arrays, <...> cmds, shoot, burn, path/here/there, hatch, {...} & ^) / CPython WASI',
        'https://github.com/JaqStoot/DragonsRCool',
        [
            (_DRAGON_CTRL_1, '1:1 2:1 3:2 4:3 5:5 6:8 \n'),
            (_DRAGON_CTRL_2, '4,8,12,16\n'),
            (_DRAGON_CTRL_3, 'None|ok!|neg|zero|big\n'),
            (_DRAGON_CTRL_4, '22:2.5:4\n'),
        ],
        [
            'dragon main fire\n    < shoot "missing end" >\nextinguish\n',
            'dragon main fire\n    < undeclared : 5 $ >\nextinguish\nend\n',
            'dragon main fire\n    < hatch unknown_fn [1] >\nextinguish\nend\n',
            'dragon main fire\n    < small a (2) : 0 $ >\n    < shoot a(5) >\nextinguish\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83010a.py', k], tests, ref)
