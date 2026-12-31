import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"':
            out.append('\\"')
        elif c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127:
            out.append('\\x%02x' % ord(c))
        else:
            out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        'statechart Relay {\n'
        '  initial Idle;\n'
        '  state Idle;\n'
        '  state Done;\n'
        f'  Idle -> Done : go / out({_qstr(pre)}, "{D}", {_qstr(post)});\n'
        '}\n'
        'step go;\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return (
        f"const d='{D}';\n"
        f"std.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return (
        f"d='{D}'\n"
        f"print({repr(s)}.replace({repr(mark)},d),end='')\n"
    )


wrap = {'statemate60017': emit}
labels = {
    'statemate60017': [
        'Statemate',
        'Harel & Naamad Statecharts reactive engine / Python',
    ]
}
tests = [
    (
        'statechart Sync {\n  var total = 0;\n  initial Run;\n  state Run {\n    orthogonal {\n      region R1 {\n        initial A;\n        state A;\n        state B;\n        A -> B : go / total = total + 40, emit ping;\n      }\n      region R2 {\n        initial C;\n        state C;\n        state D;\n        C -> D : ping / total = total + 2;\n      }\n    }\n  }\n}\nstep go;\nprintln(total);\n',
        '42\n',
    ),
    (
        'statechart Hist {\n  initial Work;\n  state Work {\n    initial S1;\n    history H;\n    state S1;\n    state S2 { entry / out("S2"); }\n    S1 -> S2 : adv;\n  }\n  state Paused;\n  Work -> Paused : pause;\n  Paused -> Work.H : resume;\n}\nstep adv;\nstep pause;\nstep resume;\n',
        'S2S2',
    ),
    (
        'statechart Guarded {\n  var n = 1;\n  initial Off;\n  state Off;\n  state On {\n    entry / out("ON:", n);\n  }\n  Off -> On : toggle [n == 1] / n = n * 7;\n}\nstep toggle;\n',
        'ON:7',
    ),
    (emit('sm:' + D).replace(D, 'ok'), 'sm:ok'),
]
bad = {
    'statemate60017': [
        'statechart Bad { initial Missing; state A; }',
        'statechart BadSrc { initial A; state A; A -> Missing : ev; }',
        'statechart Unterminated {',
    ]
}


def register(reg):
    reg(
        'statemate60017',
        'python',
        ['-B', '/tools/exp60017f.py', 'statemate60017'],
        tests,
        'pldb.io/concepts/statemate.html',
    )
