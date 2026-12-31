import json

D = '__INSERT_TABLE__'
K = 'tmcb80042'


class Source(str):
    pass


def _encode_literal_parts(s):
    if not s:
        return []
    segs = s.split('"')
    parts = []
    for i, seg in enumerate(segs):
        if seg:
            parts.append('{"' + seg + '"}')
        if i + 1 < len(segs):
            parts.append('{char}{34}')
    return parts


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    if '"' not in d:
        return d
    return '};{char}{34};{"'.join(d.split('"'))


def emit_tmcb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _encode_literal_parts(left) + ['{"' + D + '"}'] + _encode_literal_parts(right)
    body = '{{print}{' + ';'.join(parts) + '}}\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@TMCB_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'const enc = d.includes(\'"\') ? d.split(\'"\').join(\'"};{char}{34};{"\') : d;\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        'enc = d.replace(\'"\', \'"};{char}{34};{"\') if \'"\' in d else d\n'
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['TMCB', 'Too Many Curly Brackets functional/imperative language ({name}={expr}, {add}/{mul}/{print}/{char}/{while}/{if}/{else}, user functions) / QuickJS'],
}

wrap = {K: emit_tmcb}

bad = {
    K: [
        '{{print}{{"unclosed',
        '{{unknownfn}{{1}}}',
        '{{x}={1}/{0}}',
    ]
}


def register(reg):
    tests = [
        (
            '{{}{comment}}\n'
            '{{print}{{"val="};{{45}+{10}}/{5};{char}{10}}}\n',
            'val=11\n',
        ),
        (
            '{{i}={1}}\n'
            '{{while}{{{i}<={5}};\n'
            '  {{if}{{{i}%{2}}=={0};{print}{{"E"}}}};\n'
            '  {else}{{print}{{"O"}}};\n'
            '  {{if}{{{i}=={4}};{break}{}}};\n'
            '  {{i}={{i}+{1}}}}}\n'
            '{{print}{{char}{10}}}\n',
            'OEOE\n',
        ),
        (
            '{{sq}{x}{{{x}*{x}}}}\n'
            '{{s}={"ABCDE"}}\n'
            '{{c}={input char}{}}\n'
            '{{print}{{{sq}{7}};{":"};{s{{2}}};{":"};{type}{{s}};{":"};{exists}{{sq}};{":"};{c};{char}{10}}}\n',
            '49:C:2:1:26\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80042b_tmcb.js'], tests, 'https://esolangs.org/wiki/TMCB')
