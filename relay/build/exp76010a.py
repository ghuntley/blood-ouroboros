"""Builder module for Wave 760 Lane 10 (exp76010): Post Dominos."""

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_postdom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = [f'"{_esc_dq(a)}{D}{_esc_dq(b)}" ""']
    for i in range(128):
        lines.append(f'"" "{_esc_dq(chr(i))}"')
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"const d='{D}';std.out.puts("
        + json.dumps(t.replace(D, m))
        + f".split({json.dumps(m)}).join(d));"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"d='{D}';print("
        + json.dumps(t.replace(D, m))
        + f".replace({json.dumps(m)},d),end='')"
    )


SPECS = {
    'postdom76010': (
        'Post Dominos',
        'Post correspondence problem declarative string-matching dominoes / QuickJS',
        'esolangs.org/wiki/Post_Dominos',
        [
            (
                '1 1101\n101 10\n01 1\n1101 1\n',
                '110110101',
            ),
            (
                '"ab" "a"\n"ba" "bb"\n"b" "ab"\n',
                'abbab',
            ),
            (
                '1 101\n10 00\n011 11\n',
                '101110011',
            ),
            (
                '"Hello, World!" "Hello, World!"\n',
                'Hello, World!',
            ),
        ],
        [
            '0 01\n10 1\n',
            'single_token_only\n',
            '"unclosed "ok"\n',
            '',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
wrap = {'postdom76010': emit_postdom}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp76010a_{k}.js'], tests, ref)
