import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'InfiniteSource({_qstr(pre)}) -> Print("", CONTENTS true) -> Discard;\n'
        f'InfiniteSource("{D}") -> Print("", CONTENTS true) -> Discard;\n'
        f'InfiniteSource({_qstr(post)}) -> Print("", CONTENTS true) -> Discard;\n'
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
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'click64030': emit}
labels = {
    'click64030': [
        'Click',
        'Eddie Kohler Click Modular Router configuration & Script/Print pipeline language / QuickJS',
    ]
}
tests = [
    (
        'elementclass Tagger {\n'
        '  $tag |\n'
        '  input -> Strip(2) -> Print($tag, CONTENTS true) -> output;\n'
        '};\n'
        'InfiniteSource("xxPKT") -> Queue(10) -> Tagger("TAG:") -> Discard;\n',
        'TAG:PKT',
    ),
    (
        'sc :: Script(\n'
        '  set i 1,\n'
        '  set s 0,\n'
        '  label loop,\n'
        '  set s (add s i),\n'
        '  set i (add i 1),\n'
        '  goto loop (le i 4),\n'
        '  print "SUM=" + s\n'
        ');\n',
        'SUM=10',
    ),
    (
        'InfiniteSource("A") -> p :: Print("P=", CONTENTS true) -> Discard;\n'
        'sc2 :: Script(set x 7, print ":" + (mul x 6));\n',
        ':42P=A',
    ),
    (emit('click:' + D).replace(D, 'ok'), 'click:ok'),
]
bad = {
    'click64030': [
        'UnknownElement("x") -> Discard;\n',
        'Script(print undefined_var);\n',
        'Script(goto missing_label);\n',
    ]
}


def register(reg):
    reg(
        'click64030',
        'qjs',
        ['--std', '--script', '/tools/exp64030b_click.js'],
        tests,
        'github.com/kohler/click',
    )
